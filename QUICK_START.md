# ⚡ Démarrage Rapide

## Installation en 5 Minutes

```bash
# 1. Exécuter le script d'installation automatique
chmod +x setup.sh
./setup.sh

# 2. Démarrer le serveur
python manage.py runserver
```

## Accès Rapide

- **Interface Web**: http://localhost:8000/
- **API Swagger**: http://localhost:8000/api/docs/
- **Admin Panel**: http://localhost:8000/admin/

## Première Utilisation

### 1. Se Connecter à l'Admin
1. Aller sur http://localhost:8000/admin/
2. Utiliser les identifiants du superutilisateur créé

### 2. Créer des Catégories et Tags
```python
# Via Django Shell
python manage.py shell

from apps.articles.models import Category, Tag

# Créer des catégories
Category.objects.create(name="Technologie", description="Articles sur la tech")
Category.objects.create(name="Science", description="Articles scientifiques")
Category.objects.create(name="Culture", description="Art et culture")

# Créer des tags
Tag.objects.create(name="Python")
Tag.objects.create(name="Django")
Tag.objects.create(name="IA")
Tag.objects.create(name="Web")
```

### 3. Créer un Premier Article

**Via Interface Web:**
1. Aller sur http://localhost:8000/editor/
2. Remplir le formulaire:
   - Titre: "Mon Premier Article"
   - Contenu (Markdown):
```markdown
# Bienvenue sur Blog Platform

Ceci est mon **premier article** sur cette plateforme.

## Fonctionnalités

- Markdown support
- Prévisualisation en temps réel
- Upload d'images
- Système de commentaires

## Code Example

```python
def hello_world():
    print("Hello, Blog Platform!")
```

Profitez de la plateforme !
```
3. Sélectionner une catégorie et des tags
4. Changer le statut à "Publié"
5. Cliquer sur "Enregistrer"

**Via API:**
```bash
# 1. Obtenir un token
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "votre_password"
  }'

# 2. Créer un article
curl -X POST http://localhost:8000/api/articles/articles/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer VOTRE_TOKEN" \
  -d '{
    "title": "Mon Premier Article",
    "content": "# Hello World\n\nCeci est mon article en **Markdown**",
    "status": "published"
  }'
```

## Endpoints API Essentiels

### Authentication
```bash
# Login
POST /api/token/
Body: {"username": "admin", "password": "password"}

# Refresh
POST /api/token/refresh/
Body: {"refresh": "your_refresh_token"}
```

### Articles
```bash
# Liste
GET /api/articles/articles/

# Créer
POST /api/articles/articles/
Headers: Authorization: Bearer <token>

# Recherche
GET /api/articles/search/?q=python

# Trending
GET /api/articles/articles/trending/
```

### Commentaires
```bash
# Lister
GET /api/comments/comments/?article=<article_id>

# Créer
POST /api/comments/comments/
Body: {"article": 1, "content": "Super article!"}
```

### Interactions
```bash
# Liker un article
POST /api/interactions/likes/
Body: {"article": 1}

# Suivre un auteur
POST /api/interactions/follows/
Body: {"following_id": 2}
```

## Tests Rapides

### Test 1: Vérifier l'Installation
```bash
python manage.py check
# Devrait retourner: System check identified no issues (0 silenced).
```

### Test 2: Créer un Article de Test
```bash
python manage.py shell
```

```python
from apps.users.models import User
from apps.articles.models import Article, Category

# Créer un utilisateur de test
user = User.objects.create_user(
    username='testuser',
    email='test@example.com',
    password='Test123!',
    role='author'
)

# Créer une catégorie
category = Category.objects.create(name="Test")

# Créer un article
article = Article.objects.create(
    title="Article de Test",
    content="# Test\n\nCeci est un test",
    author=user,
    category=category,
    status='published'
)

print(f"Article créé: {article.slug}")
```

### Test 3: Recherche Full-Text
```bash
# Via navigateur ou curl
curl "http://localhost:8000/api/articles/search/?q=test"
```

## Interface Web - Navigation

1. **Accueil** (`/`):
   - Articles récents
   - Catégories
   - Tags populaires

2. **Lecture d'Article** (`/article/<slug>/`):
   - Contenu complet
   - Commentaires
   - Articles similaires

3. **Éditeur** (`/editor/`):
   - Création/Édition
   - Prévisualisation Markdown
   - Upload d'images

4. **Profil Auteur** (`/author/<username>/`):
   - Tous les articles de l'auteur
   - Statistiques
   - Bouton follow

5. **Dashboard** (`/dashboard/`):
   - Graphiques Plotly
   - Statistiques personnelles
   - Liste des articles

6. **Recherche** (`/search/`):
   - Recherche full-text
   - Filtres catégories/tags
   - Tri

## Commandes Utiles

```bash
# Créer un superuser
python manage.py createsuperuser

# Migrations
python manage.py makemigrations
python manage.py migrate

# Shell Django
python manage.py shell

# Collecter les fichiers statiques
python manage.py collectstatic

# Tests
python manage.py test

# Dump data
python manage.py dumpdata > backup.json

# Load data
python manage.py loaddata backup.json
```

## Services Optionnels

### Démarrer Celery (Tâches asynchrones)
```bash
# Worker
celery -A config worker -l info

# Beat (tâches périodiques)
celery -A config beat -l info

# Flower (monitoring)
pip install flower
celery -A config flower
# Accès: http://localhost:5555
```

### Redis Commander (GUI Redis)
```bash
npm install -g redis-commander
redis-commander
# Accès: http://localhost:8081
```

## Problèmes Courants

### Port 8000 déjà utilisé
```bash
# Utiliser un autre port
python manage.py runserver 8001
```

### Erreur de connexion PostgreSQL
```bash
# Vérifier que PostgreSQL fonctionne
sudo systemctl status postgresql

# Se connecter manuellement
psql -U blog_user -d blog_platform_db
```

### Redis non disponible
```bash
# Démarrer Redis
sudo systemctl start redis-server

# Vérifier
redis-cli ping
```

### Static files not found
```bash
python manage.py collectstatic --noinput
```

## Prochaines Étapes

1. ✅ Explorer l'API avec Swagger UI
2. ✅ Créer plusieurs articles
3. ✅ Tester le système de commentaires
4. ✅ Personnaliser les catégories et tags
5. ✅ Explorer le dashboard analytics
6. ✅ Lire la documentation complète dans README.md

## Support

- Documentation API: http://localhost:8000/api/docs/
- Logs: `python manage.py runserver --traceback`
- Django Debug Toolbar (si installé)

Bon développement ! 🚀
