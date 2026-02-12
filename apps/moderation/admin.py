from django.contrib import admin
from .models import Report, ModerationLog

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['id', 'reporter', 'reason', 'status', 'moderator', 'created_at']
    list_filter = ['status', 'reason', 'created_at']
    search_fields = ['reporter__username', 'description']
    date_hierarchy = 'created_at'

@admin.register(ModerationLog)
class ModerationLogAdmin(admin.ModelAdmin):
    list_display = ['moderator', 'report', 'action', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['moderator__username', 'notes']