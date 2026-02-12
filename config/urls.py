"""
URL configuration for blog_platform project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # --- INTERFACE WEB & BLOG ---
    # L'accueil est sur http://127.0.0.1:8000/
    path('', include('apps.articles.urls')),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    
    # JWT Authentication
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Apps URLs (Reste des APIs)
    path('api/users/', include('apps.users.urls')),
    
    # --- ROUTES MISES EN PAUSE (Pour éviter les erreurs d'import) ---
    # path('api/comments/', include('apps.comments.urls')),
    # path('api/interactions/', include('apps.interactions.urls')),
    # path('api/notifications/', include('apps.notifications.urls')),
    # path('api/moderation/', include('apps.moderation.urls')),
    # path('api/analytics/', include('apps.analytics.urls')),
]

# Serve media and static files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)