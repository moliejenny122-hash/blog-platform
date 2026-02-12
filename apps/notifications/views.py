from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Notification
from .serializers import NotificationSerializer

class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API pour voir et gérer ses notifications.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer

    def get_queryset(self):
        # Un utilisateur ne voit QUE ses propres notifications
        return Notification.objects.filter(recipient=self.request.user).order_by('-created_at')

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Marque une notification spécifique comme lue."""
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({'status': 'notification lue'})

    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """Marque TOUTES les notifications de l'utilisateur comme lues."""
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({'status': 'toutes les notifications sont lues'})