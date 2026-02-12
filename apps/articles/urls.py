from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .feeds import LatestArticlesFeed

# Namespace pour les templates {% url 'web:...' %}
app_name = 'web' 

# Router pour l'API JSON (Branchement des ViewSets)
router = DefaultRouter()
router.register(r'articles-api', views.ArticleViewSet, basename='article-api')
router.register(r'tags-api', views.TagViewSet, basename='tag-api')
router.register(r'categories-api', views.CategoryViewSet, basename='category-api')

urlpatterns = [
    # --- INTERFACE WEB (HTML) ---
    path('', views.ArticleListView.as_view(), name='home'),
    path('article/<slug:slug>/', views.ArticleDetailView.as_view(), name='article_detail'),
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    
    # --- ÉDITEUR (CRÉATION / MODIFICATION) ---
    # Pour la création
    path('editor/', views.ArticleCreateView.as_view(), name='article_editor'),
    # CORRECTIF : Pour la modification, on pointe vers ArticleUpdateView (et non CreateView)
    path('editor/<slug:slug>/', views.ArticleUpdateView.as_view(), name='article_editor_update'),
    
    # --- GESTION DES ARTICLES (SUPPRESSION) ---
    path('article/<slug:slug>/delete/', views.ArticleDeleteView.as_view(), name='article_delete'), 

    # --- COMMENTAIRES ---
    path('article/<slug:slug>/comment/', views.CommentCreateView.as_view(), name='comment_create'),

    # --- PROFILS ET TAXONOMIES ---
    path('profile/<str:username>/', views.ArticleListView.as_view(), name='author_profile'), 
    path('tags/<slug:slug>/', views.ArticleListView.as_view(), name='tag_detail'),
    path('categories/<slug:slug>/', views.ArticleListView.as_view(), name='category_detail'),
    
    # --- FONCTIONNALITÉS AVANCÉES ---
    # CORRECTIF : On utilise ArticleSearchView pour les résultats Web HTML
    path('search/', views.ArticleSearchView.as_view(), name='article_search'),
    path('feed/', LatestArticlesFeed(), name='article-feed'),
    
    # --- API (JSON) ---
    path('api/', include(router.urls)),
]