"""
Views for users app.
"""
from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import get_user_model
from django.db.models import Q

from .models import Profile
from .serializers import (
    UserSerializer, UserListSerializer, UserDetailSerializer,
    ChangePasswordSerializer, ProfileSerializer, UpdateProfileSettingsSerializer
)
from .permissions import IsOwnerOrReadOnly

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for user management.
    Provides CRUD operations for users.
    """
    queryset = User.objects.select_related('profile').all()
    permission_classes = [IsOwnerOrReadOnly]
    
    def get_serializer_class(self):
        """Return appropriate serializer class."""
        if self.action == 'list':
            return UserListSerializer
        elif self.action == 'retrieve':
            return UserDetailSerializer
        return UserSerializer
    
    def get_permissions(self):
        """Customize permissions based on action."""
        if self.action == 'create':
            return [AllowAny()]
        return super().get_permissions()
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current user profile."""
        serializer = UserDetailSerializer(request.user, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=False, methods=['put', 'patch'], permission_classes=[IsAuthenticated])
    def update_me(self, request):
        """Update current user profile."""
        serializer = UserSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def change_password(self, request):
        """Change user password."""
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        
        # Check old password
        if not user.check_password(serializer.validated_data['old_password']):
            return Response(
                {'old_password': 'Mot de passe incorrect.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Set new password
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response(
            {'message': 'Mot de passe changé avec succès.'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def profile_settings(self, request):
        """Get user profile settings."""
        serializer = ProfileSerializer(request.user.profile)
        return Response(serializer.data)
    
    @action(detail=False, methods=['put', 'patch'], permission_classes=[IsAuthenticated])
    def update_profile_settings(self, request):
        """Update user profile settings."""
        serializer = UpdateProfileSettingsSerializer(
            request.user.profile,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def articles(self, request, pk=None):
        """Get user's articles."""
        user = self.get_object()
        from apps.articles.models import Article
        from apps.articles.serializers import ArticleListSerializer
        
        articles = Article.objects.filter(
            author=user,
            status='published'
        ).select_related('author').prefetch_related('tags', 'category')
        
        page = self.paginate_queryset(articles)
        if page is not None:
            serializer = ArticleListSerializer(page, many=True, context={'request': request})
            return self.get_paginated_response(serializer.data)
        
        serializer = ArticleListSerializer(articles, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def followers(self, request, pk=None):
        """Get user's followers."""
        user = self.get_object()
        from apps.interactions.models import Follow
        
        follows = Follow.objects.filter(following=user).select_related('follower')
        followers = [follow.follower for follow in follows]
        
        page = self.paginate_queryset(followers)
        if page is not None:
            serializer = UserListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = UserListSerializer(followers, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def following(self, request, pk=None):
        """Get users that this user is following."""
        user = self.get_object()
        from apps.interactions.models import Follow
        
        follows = Follow.objects.filter(follower=user).select_related('following')
        following = [follow.following for follow in follows]
        
        page = self.paginate_queryset(following)
        if page is not None:
            serializer = UserListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = UserListSerializer(following, many=True)
        return Response(serializer.data)


class AuthorListView(generics.ListAPIView):
    """
    List all authors (users with author role or above).
    """
    serializer_class = UserListSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        """Get all authors."""
        return User.objects.filter(
            role__in=['author', 'moderator', 'admin']
        ).select_related('profile')


class SearchUsersView(generics.ListAPIView):
    """
    Search users by username, email, or bio.
    """
    serializer_class = UserListSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        """Search users based on query parameter."""
        query = self.request.query_params.get('q', '')
        if query:
            return User.objects.filter(
                Q(username__icontains=query) |
                Q(email__icontains=query) |
                Q(bio__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query)
            ).select_related('profile')
        return User.objects.none()
