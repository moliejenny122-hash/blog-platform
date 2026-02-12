"""
Custom permissions for users app.
"""
from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners to edit their profile.
    """
    
    def has_permission(self, request, view):
        """Allow read-only access to everyone, authenticated for write."""
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        """Allow read to everyone, write only to owner."""
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj == request.user


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Custom permission to check if user is author.
    """
    
    def has_permission(self, request, view):
        """Check if user has author role or above."""
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated and request.user.is_author


class IsModeratorOrReadOnly(permissions.BasePermission):
    """
    Custom permission to check if user is moderator.
    """
    
    def has_permission(self, request, view):
        """Check if user has moderator role or above."""
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated and request.user.is_moderator
