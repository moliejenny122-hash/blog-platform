# apps/interactions/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'likes', views.LikeViewSet, basename='like')
router.register(r'comment-likes', views.CommentLikeViewSet, basename='comment-like')
router.register(r'shares', views.ShareViewSet, basename='share')
router.register(r'follows', views.FollowViewSet, basename='follow')

urlpatterns = [
    path('', include(router.urls)),
]
