from rest_framework import serializers
from .models import Notification
from apps.users.serializers import UserListSerializer

class NotificationSerializer(serializers.ModelSerializer):
    sender = UserListSerializer(read_only=True)
    # On ajoute des infos simples sur l'article pour le lien
    article_title = serializers.ReadOnlyField(source='article.title')
    article_slug = serializers.ReadOnlyField(source='article.slug')

    class Meta:
        model = Notification
        fields = [
            'id', 'recipient', 'sender', 'notification_type', 
            'message', 'article', 'article_title', 'article_slug',
            'is_read', 'created_at'
        ]