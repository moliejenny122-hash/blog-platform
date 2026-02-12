"""
URL configuration for web interface (Django Templates).
"""
from django.urls import path
from . import web_views

app_name = 'web'

urlpatterns = [
    path('', web_views.home_view, name='home'),
    path('article/<slug:slug>/', web_views.article_detail_view, name='article_detail'),
    path('author/<str:username>/', web_views.author_profile_view, name='author_profile'),
    path('editor/', web_views.article_editor_view, name='article_editor'),
    path('editor/<slug:slug>/', web_views.article_editor_view, name='article_edit'),
    path('search/', web_views.search_view, name='search'),
    path('dashboard/', web_views.dashboard_view, name='dashboard'),
]
