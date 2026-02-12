# 🚀 Blog Platform - Application Complète et Fonctionnelle

Une plateforme de blogging complète construite avec **Django**, **Django REST Framework** et **Django Templates**.

## ✨ Fonctionnalités

### 🔐 Backend API (Django REST Framework)
- ✅ Gestion des utilisateurs (auteurs, lecteurs, modérateurs)
- ✅ Publication d'articles (titre, contenu Markdown, tags, catégories)
- ✅ Upload d'images dans les articles
- ✅ Système de commentaires imbriqués
- ✅ Likes et partages
- ✅ Système de suivi d'auteurs (Follow)
- ✅ Notifications (nouveaux articles, commentaires)
- ✅ Modération de contenu
- ✅ Recherche full-text PostgreSQL
- ✅ Statistiques (vues, engagement)
- ✅ Flux RSS
- ✅ Documentation API Swagger
- ✅ Authentification JWT

### 🌐 Interface Web (Django Templates)
- ✅ Page d'accueil avec articles récents
- ✅ Profil d'auteur
- ✅ Éditeur d'articles avec prévisualisation Markdown en temps réel
- ✅ Page de lecture avec commentaires
- ✅ Recherche et filtres
- ✅ Dashboard avec graphiques Plotly
- ✅ Design responsive (Bootstrap 5)

## 🛠️ Technologies

- **Backend**: Django 5.0, Django REST Framework 3.14
- **Base de données**: PostgreSQL (avec recherche full-text)
- **Cache & Tasks**: Redis, Celery
- **Frontend**: Bootstrap 5, EasyMDE (Markdown), Plotly.js
- **Auth**: JWT (SimpleJWT)
- **API Doc**: drf-spectacular (Swagger)

## 📦 Installation

### Prérequis

```bash
# Installer PostgreSQL
sudo apt install postgresql postgresql-contrib  # Ubuntu/Debian
brew install postgresql@14                       # macOS

# Installer Redis
sudo apt install redis-server                    # Ubuntu/Debian
brew install redis                               # macOS

# Python 3.11+
python --version
```

### Étape 1 : Configuration de la Base de Données

```bash
# Se connecter à PostgreSQL
sudo -u postgres psql

# Créer la base de données
CREATE DATABASE blog_platform_db;
CREATE USER blog_user WITH PASSWORD 'votre_password';
GRANT ALL PRIVILEGES ON DATABASE blog_platform_db TO blog_user;

# Pour PostgreSQL 15+
GRANT ALL ON SCHEMA public TO blog_user;

\q
```

### Étape 2 : Installation du Projet

```bash
# Créer l'environnement virtuel
python -m venv venv

# Activer l'environnement
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Installer les dépendances
pip install -r requirements.txt
```

### Étape 3 : Configuration

```bash
# Copier le fichier d'environnement
cp .env.example .env

# Éditer .env avec vos paramètres
nano .env
```

Configurer dans `.env`:
```env
SECRET_KEY=votre_cle_secrete_tres_longue
DEBUG=True
DB_NAME=blog_platform_db
DB_USER=blog_user
DB_PASSWORD=votre_password
DB_HOST=localhost
DB_PORT=5432
REDIS_URL=redis://localhost:6379/0
```

### Étape 4 : Migrations et Données

```bash
# Appliquer les migrations
python manage.py makemigrations
python manage.py migrate

# Créer un superutilisateur
python manage.py createsuperuser

# (Optionnel) Charger des données de test
python manage.py loaddata fixtures/sample_data.json
```

### Étape 5 : Démarrage

```bash
# Terminal 1 : Serveur Django
python manage.py runserver

# Terminal 2 (Optionnel) : Worker Celery
celery -A config worker -l info

# Terminal 3 (Optionnel) : Celery Beat
celery -A config beat -l info
```

## 🌐 Accès aux Interfaces

- **Interface Web**: http://localhost:8000/
- **API Documentation**: http://localhost:8000/api/docs/
- **Admin Panel**: http://localhost:8000/admin/
- **RSS Feed**: http://localhost:8000/api/articles/feed/

## 📚 Utilisation

### API Endpoints Principaux

#### Authentification
```bash
# Obtenir un token JWT
POST /api/token/
{
  "username": "admin",
  "password": "password"
}

# Rafraîchir le token
POST /api/token/refresh/
{
  "refresh": "your_refresh_token"
}
```

#### Articles
```bash
# Liste des articles
GET /api/articles/articles/

# Créer un article
POST /api/articles/articles/
Authorization: Bearer <token>
{
  "title": "Mon Article",
  "content": "# Titre\n\nContenu en **Markdown**",
  "status": "published"
}

# Recherche full-text
GET /api/articles/search/?q=python

# Articles tendance
GET /api/articles/articles/trending/

# Mon feed personnalisé
GET /api/articles/articles/feed/
```

#### Utilisateurs
```bash
# Inscription
POST /api/users/register/
{
  "username": "nouveau_user",
  "email": "user@example.com",
  "password": "SecurePass123!",
  "password2": "SecurePass123!"
}

# Profil
GET /api/users/profile/

# Suivre un auteur
POST /api/interactions/follows/
{
  "following_id": 2
}
```

### Interface Web

1. **Accueil**: Voir les articles récents, catégories et tags
2. **Lecture**: Cliquer sur un article pour le lire avec commentaires
3. **Écrire**: Utiliser l'éditeur Markdown avec prévisualisation en temps réel
4. **Dashboard**: Voir vos statistiques et graphiques d'engagement
5. **Profil**: Consulter le profil d'un auteur et ses articles

## 📊 Structure du Projet

```
blog_platform_fixed/
├── config/                 # Configuration Django
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
├── apps/
│   ├── users/             # Gestion utilisateurs
│   ├── articles/          # Articles, catégories, tags
│   ├── comments/          # Système de commentaires
│   ├── interactions/      # Likes, shares, follows
│   ├── notifications/     # Notifications
│   ├── moderation/        # Modération
│   └── analytics/         # Statistiques
├── templates/             # Templates Django
│   ├── base.html
│   ├── articles/
│   └── users/
├── static/                # Fichiers statiques
├── media/                 # Fichiers uploadés
├── requirements.txt       # Dépendances Python
├── manage.py
└── README.md
```

## 🔧 Fonctionnalités Détaillées

### Éditeur Markdown
- Prévisualisation en temps réel
- Toolbar avec raccourcis
- Support des images
- Code highlighting
- Tables, listes, quotes

### Recherche Full-Text
- Recherche pondérée (titre > contenu > extrait)
- Filtres par catégorie et tag
- Tri par pertinence

### Statistiques et Analytics
- Graphiques Plotly interactifs
- Vues sur 30 jours
- Articles par catégorie
- Taux d'engagement

### Système de Commentaires
- Commentaires imbriqués (réponses)
- Modération
- Notifications

## 🐛 Résolution de Problèmes

### Erreur PostgreSQL
```bash
# Vérifier que PostgreSQL est démarré
sudo systemctl status postgresql
sudo systemctl restart postgresql
```

### Erreur Redis
```bash
# Vérifier Redis
redis-cli ping  # Devrait retourner PONG

# Redémarrer
sudo systemctl restart redis-server
```

### Migrations
```bash
# Reset migrations (attention: perte de données)
python manage.py migrate --fake app_name zero
python manage.py migrate app_name
```

## 📝 TODO / Améliorations Futures

- [ ] Tests unitaires et d'intégration
- [ ] Déploiement Docker
- [ ] CI/CD avec GitHub Actions
- [ ] Upload d'images dans l'éditeur
- [ ] Système de badges/achievements
- [ ] Export PDF des articles
- [ ] API GraphQL
- [ ] Traduction i18n

## 📄 Licence

MIT License - voir LICENSE file

## 🤝 Contribution

Les contributions sont les bienvenues ! Ouvrez une issue ou un pull request.

## 📞 Support

Pour toute question ou problème :
1. Consultez la documentation API : `/api/docs/`
2. Vérifiez les logs : `python manage.py runserver --traceback`
3. Ouvrez une issue GitHub

---

**Développé avec ❤️ en utilisant Django**
