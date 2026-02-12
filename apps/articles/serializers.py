"""
Serializers for articles app.
"""
import markdown
from rest_framework import serializers
from django.utils import timezone
from django.conf import settings
from .models import Article, Tag, Category, ArticleImage, Comment
from apps.users.serializers import UserListSerializer


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug']
        read_only_fields = ['slug']


class CategorySerializer(serializers.ModelSerializer):
    articles_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'articles_count']
        read_only_fields = ['slug']
    
    def get_articles_count(self, obj):
        return obj.articles.filter(status='published').count()


class ArticleImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArticleImage
        fields = ['id', 'image', 'caption', 'uploaded_at']
        read_only_fields = ['uploaded_at']


# --- NOUVEAU : SERIALIZER POUR LES COMMENTAIRES ---
class CommentSerializer(serializers.ModelSerializer):
    author = UserListSerializer(read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'author', 'content', 'created_at', 'parent', 'replies']
        read_only_fields = ['created_at']

    def get_replies(self, obj):
        """Récupère les réponses de manière récursive (commentaires imbriqués)."""
        if obj.article_comment_replies.exists():
            return CommentSerializer(obj.article_comment_replies.all(), many=True).data
        return []


class ArticleListSerializer(serializers.ModelSerializer):
    author = UserListSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    is_liked = serializers.SerializerMethodField()
    
    class Meta:
        model = Article
        fields = [
            'id', 'title', 'slug', 'excerpt', 'author', 'category',
            'tags', 'featured_image', 'status', 'views_count',
            'likes_count', 'comments_count', 'shares_count',
            'published_at', 'created_at', 'is_liked'
        ]
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            # Import local pour éviter les imports circulaires
            from apps.interactions.models import Like
            return Like.objects.filter(user=request.user, article=obj).exists()
        return False


class ArticleDetailSerializer(serializers.ModelSerializer):
    author = UserListSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    images = ArticleImageSerializer(many=True, read_only=True)
    comments = serializers.SerializerMethodField() # Liste des commentaires
    is_liked = serializers.SerializerMethodField()
    is_author = serializers.SerializerMethodField()
    
    class Meta:
        model = Article
        fields = [
            'id', 'title', 'slug', 'content', 'content_html', 'excerpt',
            'author', 'category', 'tags', 'featured_image', 'images',
            'status', 'views_count', 'likes_count', 'comments_count',
            'shares_count', 'meta_description', 'meta_keywords', 
            'published_at', 'created_at', 'updated_at',
            'is_liked', 'is_author', 'comments'
        ]
        read_only_fields = [
            'slug', 'content_html', 'views_count', 'likes_count',
            'comments_count', 'shares_count', 'published_at',
            'created_at', 'updated_at'
        ]

    def get_comments(self, obj):
        """Récupère uniquement les commentaires racines (pas les réponses directes)."""
        comments = obj.article_comments_list.filter(parent=None)
        return CommentSerializer(comments, many=True).data
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            from apps.interactions.models import Like
            return Like.objects.filter(user=request.user, article=obj).exists()
        return False
    
    def get_is_author(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.author == request.user
        return False


class ArticleCreateUpdateSerializer(serializers.ModelSerializer):
    tags = serializers.PrimaryKeyRelatedField(many=True, queryset=Tag.objects.all(), required=False)
    tag_names = serializers.ListField(child=serializers.CharField(), write_only=True, required=False)
    
    class Meta:
        model = Article
        fields = [
            'title', 'content', 'excerpt', 'category', 'tags',
            'tag_names', 'featured_image', 'status',
            'meta_description', 'meta_keywords'
        ]
    
    def create(self, validated_data):
        tag_names = validated_data.pop('tag_names', [])
        tags = validated_data.pop('tags', [])
        for name in tag_names:
            tag, _ = Tag.objects.get_or_create(name=name.strip())
            tags.append(tag)
        
        article = Article.objects.create(**validated_data)
        article.tags.set(tags)
        
        if article.status == 'published' and not article.published_at:
            article.published_at = timezone.now()
            article.save()
        return article

    def update(self, instance, validated_data):
        tag_names = validated_data.pop('tag_names', None)
        tags = validated_data.pop('tags', None)
        
        if tag_names is not None:
            tag_objects = [Tag.objects.get_or_create(name=n.strip())[0] for n in tag_names]
            instance.tags.set(tag_objects)
        elif tags is not None:
            instance.tags.set(tags)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if instance.status == 'published' and not instance.published_at:
            instance.published_at = timezone.now()
        
        instance.save()
        return instance


class ArticleMarkdownPreviewSerializer(serializers.Serializer):
    content = serializers.CharField()
    
    def validate_content(self, value):
        exts = getattr(settings, 'MARKDOWN_EXTENSIONS', ['extra', 'codehilite'])
        return markdown.markdown(value, extensions=exts)