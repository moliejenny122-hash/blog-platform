from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard_stats, name='dashboard-stats'),
    path('articles/<int:article_id>/stats/', views.article_stats, name='article-stats'),
]