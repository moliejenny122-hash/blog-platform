"""
Serializers for users app.
"""
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, Profile


class ProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile."""
    
    class Meta:
        model = Profile
        fields = [
            'followers_count', 'following_count', 'articles_count',
            'total_views', 'total_likes', 'email_notifications',
            'weekly_digest', 'allow_comments'
        ]
        read_only_fields = [
            'followers_count', 'following_count', 'articles_count',
            'total_views', 'total_likes'
        ]


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user model."""
    profile = ProfileSerializer(read_only=True)
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'role', 'bio', 'avatar',
            'website', 'twitter', 'github', 'linkedin',
            'is_verified', 'created_at', 'updated_at', 'profile'
        ]
        read_only_fields = ['id', 'is_verified', 'created_at', 'updated_at']
        extra_kwargs = {
            'email': {'required': True}
        }
    
    def validate(self, attrs):
        """Validate password confirmation."""
        if 'password' in attrs and 'password_confirm' in attrs:
            if attrs['password'] != attrs['password_confirm']:
                raise serializers.ValidationError({
                    "password": "Les mots de passe ne correspondent pas."
                })
        return attrs
    
    def create(self, validated_data):
        """Create user with encrypted password."""
        validated_data.pop('password_confirm', None)
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
    
    def update(self, instance, validated_data):
        """Update user, handling password separately."""
        validated_data.pop('password_confirm', None)
        password = validated_data.pop('password', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if password:
            instance.set_password(password)
        
        instance.save()
        return instance


class UserListSerializer(serializers.ModelSerializer):
    """Simplified serializer for user lists."""
    articles_count = serializers.IntegerField(source='profile.articles_count', read_only=True)
    followers_count = serializers.IntegerField(source='profile.followers_count', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'avatar', 'bio', 'articles_count', 'followers_count'
        ]


class UserDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for user profile view."""
    profile = ProfileSerializer(read_only=True)
    is_following = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'bio', 'avatar', 'website', 'twitter', 'github',
            'linkedin', 'is_verified', 'created_at', 'profile', 'is_following'
        ]
    
    def get_is_following(self, obj):
        """Check if current user is following this user."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            from apps.interactions.models import Follow
            return Follow.objects.filter(
                follower=request.user,
                following=obj
            ).exists()
        return False


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change."""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(required=True)
    
    def validate(self, attrs):
        """Validate password confirmation."""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({
                "new_password": "Les mots de passe ne correspondent pas."
            })
        return attrs


class UpdateProfileSettingsSerializer(serializers.ModelSerializer):
    """Serializer for updating profile settings."""
    
    class Meta:
        model = Profile
        fields = ['email_notifications', 'weekly_digest', 'allow_comments']
