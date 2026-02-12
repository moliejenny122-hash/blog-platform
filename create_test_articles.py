import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.articles.models import Article, Category
from apps.users.models import User

# Récupérer l'utilisateur
user = User.objects.first()

# Créer une catégorie
category, _ = Category.objects.get_or_create(
    name="Technologie",
    defaults={'slug': 'technologie', 'description': 'Articles sur la tech'}
)

# Créer des articles
articles_data = [
    {
        'title': 'Introduction à Python',
        'content': '''Python est un langage de programmation puissant et facile à apprendre. 
        
Il est utilisé dans le développement web, l'analyse de données, l'intelligence artificielle et bien plus encore.

Caractéristiques principales:
- Syntaxe claire et lisible
- Grande bibliothèque standard
- Communauté active
- Polyvalent et portable''',
    },
    {
        'title': 'Django pour les débutants',
        'content': '''Django est un framework web Python de haut niveau qui encourage le développement rapide.

Avantages de Django:
- Architecture MVT (Model-View-Template)
- Admin intégré
- ORM puissant
- Sécurité renforcée

Parfait pour créer des applications web robustes rapidement!''',
    },
    {
        'title': 'Créer une application mobile avec Kivy',
        'content': '''Kivy est un framework Python pour créer des applications multiplateformes.

Points forts:
- Python natif
- Interface tactile optimisée
- Compatible iOS, Android, Windows, Mac, Linux
- Open source et gratuit

Idéal pour développer des apps mobiles en Python!''',
    }
]

for data in articles_data:
    Article.objects.get_or_create(
        title=data['title'],
        defaults={
            'content': data['content'],
            'author': user,
            'category': category,
            'status': 'published'
        }
    )

print("✅ 3 articles créés avec succès!")
