"""
Views for articles app.
Version : Finale Simplifiée (Web + Dashboard + API REST)
"""
from django.db.models import Q, F, Count, Sum
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, DeleteView, UpdateView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.utils.text import slugify

# Rest Framework imports
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.decorators import action

# Local imports
from .models import Article, Tag, Category, Comment
from .serializers import (
    ArticleListSerializer, ArticleDetailSerializer,
    ArticleCreateUpdateSerializer, TagSerializer,
    CategorySerializer
)
from .permissions import IsArticleAuthorOrReadOnly

# =================================================================
# 🌐 VUES WEB (INTERFACE UTILISATEUR)
# =================================================================

class ArticleListView(ListView):
    """Page d'accueil : Affiche les articles publiés"""
    model = Article
    template_name = 'articles/home.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        return Article.objects.filter(status='published').select_related('author', 'category').order_by('-published_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.annotate(
            article_count=Count('articles', filter=Q(articles__status='published'))
        )
        return context


class ArticleDetailView(DetailView):
    """Lecture d'un article"""
    model = Article
    template_name = 'articles/detail.html'
    context_object_name = 'article'
    slug_field = 'slug'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        Article.objects.filter(pk=self.object.pk).update(views_count=F('views_count') + 1)
        context['comments'] = self.object.article_comments_list.filter(parent=None).select_related('author')
        return context


class ArticleSearchView(ListView):
    """Résultats de la recherche"""
    model = Article
    template_name = 'articles/search_results.html'
    context_object_name = 'articles'

    def get_queryset(self):
        query = self.request.GET.get('q')
        if query:
            return Article.objects.filter(
                Q(title__icontains=query) | Q(content__icontains=query),
                status='published'
            ).distinct().select_related('author', 'category')
        return Article.objects.none()


class CommentCreateView(LoginRequiredMixin, CreateView):
    """Enregistre un commentaire"""
    def post(self, request, *args, **kwargs):
        article = get_object_or_404(Article, slug=self.kwargs.get('slug'))
        content = request.POST.get('content')
        if content:
            Comment.objects.create(
                article=article,
                author=request.user,
                content=content
            )
            messages.success(request, "Commentaire ajouté !")
        return redirect('web:article_detail', slug=article.slug)


class DashboardView(LoginRequiredMixin, TemplateView):
    """Dashboard"""
    template_name = 'articles/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_articles = Article.objects.filter(author=self.request.user).order_by('-created_at')
        
        context['articles'] = user_articles
        context['articles_count'] = user_articles.count()
        
        # ✅ CORRECTION : Calcul du total des vues
        total_views = user_articles.aggregate(Sum('views_count'))['views_count__sum'] or 0
        context['total_views'] = total_views
        
        return context


class ArticleCreateView(LoginRequiredMixin, CreateView):
    """Éditeur de création"""
    model = Article
    template_name = 'articles/editor.html'
    fields = ['title', 'content', 'category', 'status', 'featured_image']
    success_url = reverse_lazy('web:dashboard')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories_list'] = Category.objects.all().order_by('name')
        return context

    def form_valid(self, form):
        form.instance.author = self.request.user
        if not form.instance.slug:
            base_slug = slugify(form.instance.title)
            unique_slug = base_slug
            counter = 1
            while Article.objects.filter(slug=unique_slug).exists():
                unique_slug = f"{base_slug}-{counter}"
                counter += 1
            form.instance.slug = unique_slug
        messages.success(self.request, "Article créé avec succès !")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Erreur dans le formulaire. Vérifiez les champs.")
        return super().form_invalid(form)


class ArticleUpdateView(LoginRequiredMixin, UpdateView):
    """Éditeur de modification"""
    model = Article
    template_name = 'articles/editor.html'
    fields = ['title', 'content', 'category', 'status', 'featured_image']
    success_url = reverse_lazy('web:dashboard')

    def get_queryset(self):
        return Article.objects.filter(author=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories_list'] = Category.objects.all().order_by('name')
        return context

    def form_valid(self, form):
        messages.success(self.request, "Article mis à jour avec succès !")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Erreur dans le formulaire. Vérifiez les champs.")
        return super().form_invalid(form)


class ArticleDeleteView(LoginRequiredMixin, DeleteView):
    """Suppression d'article"""
    model = Article
    success_url = reverse_lazy('web:dashboard')

    def get_queryset(self):
        return self.model.objects.filter(author=self.request.user)


# =================================================================
# 🚀 VUES API (REST FRAMEWORK)
# =================================================================

class ArticleViewSet(viewsets.ModelViewSet):
    """API REST"""
    permission_classes = [IsAuthenticatedOrReadOnly, IsArticleAuthorOrReadOnly]
    queryset = Article.objects.all()

    def get_serializer_class(self):
        if self.action == 'list': 
            return ArticleListSerializer
        elif self.action in ['create', 'update', 'partial_update']: 
            return ArticleCreateUpdateSerializer
        return ArticleDetailSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = 'slug'


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = 'slug'