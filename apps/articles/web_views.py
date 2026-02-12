"""
Web views for Django Templates interface.
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.utils.text import slugify
from .models import Article, Category, Tag


def home_view(request):
    """Page d'accueil avec articles récents."""
    articles = Article.objects.filter(
        status='published'
    ).select_related('author', 'category').order_by('-published_at')[:12]

    categories = Category.objects.annotate(
        article_count=Count('articles', filter=Q(articles__status='published'))
    )

    return render(request, 'articles/home.html', {
        'articles': articles,
        'categories': categories,
    })


@login_required
def article_editor_view(request, slug=None):
    """L'ÉDITEUR COMPLET : Gère la création, l'édition et les catégories."""
    article = None

    if slug:
        article = get_object_or_404(Article, slug=slug, author=request.user)

    # ── TOUJOURS chargé, avant POST et GET ──
    categories_list = Category.objects.all().order_by('name')

    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        status = request.POST.get('status')
        category_id = request.POST.get('category')
        featured_image = request.FILES.get('featured_image')

        if not title or not title.strip():
            messages.error(request, "Le titre est obligatoire.")
            return render(request, 'articles/editor.html', {
                'article': article,
                'categories_list': categories_list,
            })

        if not category_id:
            messages.error(request, "Veuillez sélectionner une catégorie.")
            return render(request, 'articles/editor.html', {
                'article': article,
                'categories_list': categories_list,
            })

        if not article:
            article = Article(author=request.user)

        article.title = title
        article.content = content
        article.status = status

        if not article.slug:
            base_slug = slugify(title)
            unique_slug = base_slug
            counter = 1
            while Article.objects.filter(slug=unique_slug).exclude(pk=article.pk if article.pk else None).exists():
                unique_slug = f"{base_slug}-{counter}"
                counter += 1
            article.slug = unique_slug

        article.category_id = category_id

        if featured_image:
            article.featured_image = featured_image

        article.save()
        messages.success(request, "L'article a bien été enregistré !")
        return redirect('web:dashboard')

    return render(request, 'articles/editor.html', {
        'article': article,
        'categories_list': categories_list,
    })


@login_required
def dashboard_view(request):
    """Tableau de bord de l'auteur."""
    articles = Article.objects.filter(author=request.user).order_by('-created_at')
    total_views = sum(article.views_count for article in articles)

    return render(request, 'articles/dashboard.html', {
        'articles': articles,
        'articles_count': articles.count(),
        'total_views': total_views,
    })


def article_detail_view(request, slug):
    """Détail de l'article."""
    article = get_object_or_404(Article, slug=slug)
    Article.objects.filter(pk=article.pk).update(views_count=article.views_count + 1)
    return render(request, 'articles/detail.html', {'article': article})


@login_required
def article_delete_view(request, slug):
    """Suppression d'un article."""
    article = get_object_or_404(Article, slug=slug, author=request.user)
    if request.method == 'POST':
        article.delete()
        messages.success(request, "Article supprimé.")
    return redirect('web:dashboard')


def search_view(request):
    """Moteur de recherche."""
    query = request.GET.get('q', '')
    articles = Article.objects.filter(status='published')
    if query:
        articles = articles.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        )
    return render(request, 'articles/search.html', {
        'articles': articles,
        'query': query,
    })