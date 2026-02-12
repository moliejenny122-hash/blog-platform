from rest_framework import serializers
from .models import Report, ModerationLog
from apps.users.serializers import UserListSerializer

class ReportSerializer(serializers.ModelSerializer):
    """Serializer for Report model."""
    reporter = UserListSerializer(read_only=True)
    moderator = UserListSerializer(read_only=True)
    
    class Meta:
        model = Report
        fields = [
            'id', 'reporter', 'article', 'comment', 'reported_user',
            'reason', 'description', 'status', 'moderator',
            'moderator_notes', 'resolution_date', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'reporter', 'status', 'moderator', 'moderator_notes',
            'resolution_date', 'created_at', 'updated_at'
        ]
    
    def validate(self, attrs):
        """Validate that at least one content type is reported."""
        if not any([attrs.get('article'), attrs.get('comment'), attrs.get('reported_user')]):
            raise serializers.ValidationError(
                "Vous devez signaler au moins un article, commentaire ou utilisateur."
            )
        return attrs


class ModerationLogSerializer(serializers.ModelSerializer):
    """Serializer for ModerationLog model."""
    moderator = UserListSerializer(read_only=True)
    
    class Meta:
        model = ModerationLog
        fields = ['id', 'moderator', 'report', 'action', 'notes', 'created_at']
        read_only_fields = ['moderator', 'created_at']