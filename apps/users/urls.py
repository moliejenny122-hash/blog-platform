"""
URL configuration for users app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'', views.UserViewSet, basename='user')

urlpatterns = [
    path('authors/', views.AuthorListView.as_view(), name='author-list'),
    path('search/', views.SearchUsersView.as_view(), name='user-search'),
    path('', include(router.urls)),
]
