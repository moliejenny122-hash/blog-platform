from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from apps.users.permissions import IsModeratorOrReadOnly
from .models import Report, ModerationLog
from .serializers import ReportSerializer, ModerationLogSerializer

class ReportViewSet(viewsets.ModelViewSet):
    """ViewSet for content reports."""
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get reports based on user role."""
        if self.request.user.is_moderator:
            return Report.objects.select_related(
                'reporter', 'moderator', 'article', 'comment', 'reported_user'
            ).all()
        else:
            # Regular users can only see their own reports
            return Report.objects.filter(
                reporter=self.request.user
            ).select_related('moderator', 'article', 'comment')
    
    def perform_create(self, serializer):
        """Set the reporter when creating a report."""
        serializer.save(reporter=self.request.user)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated, IsModeratorOrReadOnly])
    def pending(self, request):
        """Get pending reports (moderators only)."""
        reports = Report.objects.filter(
            status='pending'
        ).select_related('reporter', 'article', 'comment', 'reported_user')
        
        page = self.paginate_queryset(reports)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(reports, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsModeratorOrReadOnly])
    def resolve(self, request, pk=None):
        """Resolve a report (moderators only)."""
        report = self.get_object()
        report.status = 'resolved'
        report.moderator = request.user
        report.moderator_notes = request.data.get('notes', '')
        report.resolution_date = timezone.now()
        report.save()
        
        # Log the action
        ModerationLog.objects.create(
            moderator=request.user,
            report=report,
            action='approve',
            notes=request.data.get('notes', '')
        )
        
        return Response({'status': 'Report resolved'})
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsModeratorOrReadOnly])
    def reject(self, request, pk=None):
        """Reject a report (moderators only)."""
        report = self.get_object()
        report.status = 'rejected'
        report.moderator = request.user
        report.moderator_notes = request.data.get('notes', '')
        report.resolution_date = timezone.now()
        report.save()
        
        # Log the action
        ModerationLog.objects.create(
            moderator=request.user,
            report=report,
            action='reject',
            notes=request.data.get('notes', '')
        )
        
        return Response({'status': 'Report rejected'})
    
    @action(detail=False, methods=['get'])
    def my_reports(self, request):
        """Get current user's reports."""
        reports = Report.objects.filter(
            reporter=request.user
        ).select_related('moderator', 'article', 'comment')
        
        page = self.paginate_queryset(reports)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(reports, many=True)
        return Response(serializer.data)


class ModerationLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for moderation logs (moderators only)."""
    serializer_class = ModerationLogSerializer
    permission_classes = [IsAuthenticated, IsModeratorOrReadOnly]
    
    def get_queryset(self):
        """Get moderation logs."""
        return ModerationLog.objects.select_related(
            'moderator', 'report'
        ).all()