#!/bin/bash

echo "========================================="
echo "🚀 Blog Platform - Installation"
echo "========================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

success() {
    echo -e "${GREEN}✓ $1${NC}"
}

error() {
    echo -e "${RED}✗ $1${NC}"
}

warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Check Python
echo "1. Vérification de Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    success "Python $PYTHON_VERSION trouvé"
else
    error "Python 3 n'est pas installé"
    exit 1
fi

# Check PostgreSQL
echo ""
echo "2. Vérification de PostgreSQL..."
if command -v psql &> /dev/null; then
    success "PostgreSQL trouvé"
else
    warning "PostgreSQL n'est pas installé"
    echo "Installer avec:"
    echo "  Ubuntu/Debian: sudo apt install postgresql postgresql-contrib"
    echo "  macOS: brew install postgresql@14"
fi

# Check Redis
echo ""
echo "3. Vérification de Redis..."
if command -v redis-cli &> /dev/null; then
    if redis-cli ping &> /dev/null; then
        success "Redis est installé et fonctionne"
    else
        warning "Redis est installé mais ne fonctionne pas"
        echo "Démarrer avec: sudo systemctl start redis-server"
    fi
else
    warning "Redis n'est pas installé"
    echo "Installer avec:"
    echo "  Ubuntu/Debian: sudo apt install redis-server"
    echo "  macOS: brew install redis"
fi

# Create virtual environment
echo ""
echo "4. Création de l'environnement virtuel..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    success "Environnement virtuel créé"
else
    warning "Environnement virtuel existe déjà"
fi

# Activate virtual environment
echo ""
echo "5. Activation de l'environnement virtuel..."
source venv/bin/activate 2>/dev/null || . venv/bin/activate 2>/dev/null
if [ $? -eq 0 ]; then
    success "Environnement virtuel activé"
else
    error "Impossible d'activer l'environnement virtuel"
    exit 1
fi

# Install dependencies
echo ""
echo "6. Installation des dépendances Python..."
pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
if [ $? -eq 0 ]; then
    success "Dépendances installées"
else
    error "Erreur lors de l'installation des dépendances"
    exit 1
fi

# Create .env file
echo ""
echo "7. Configuration de l'environnement..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    success "Fichier .env créé"
    warning "N'oubliez pas de configurer .env avec vos paramètres !"
else
    warning "Fichier .env existe déjà"
fi

# Database setup
echo ""
echo "8. Configuration de la base de données..."
read -p "Voulez-vous créer la base de données PostgreSQL maintenant? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    read -p "Nom de la base de données [blog_platform_db]: " DB_NAME
    DB_NAME=${DB_NAME:-blog_platform_db}
    
    read -p "Nom d'utilisateur PostgreSQL [blog_user]: " DB_USER
    DB_USER=${DB_USER:-blog_user}
    
    read -sp "Mot de passe PostgreSQL: " DB_PASSWORD
    echo
    
    sudo -u postgres psql << EOF
CREATE DATABASE $DB_NAME;
CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;
ALTER DATABASE $DB_NAME OWNER TO $DB_USER;
\q
EOF
    
    if [ $? -eq 0 ]; then
        success "Base de données créée"
        
        # Update .env
        sed -i "s/DB_NAME=.*/DB_NAME=$DB_NAME/" .env
        sed -i "s/DB_USER=.*/DB_USER=$DB_USER/" .env
        sed -i "s/DB_PASSWORD=.*/DB_PASSWORD=$DB_PASSWORD/" .env
    else
        error "Erreur lors de la création de la base de données"
    fi
fi

# Run migrations
echo ""
echo "9. Application des migrations..."
python manage.py makemigrations
python manage.py migrate
if [ $? -eq 0 ]; then
    success "Migrations appliquées"
else
    error "Erreur lors des migrations"
    exit 1
fi

# Create superuser
echo ""
echo "10. Création du superutilisateur..."
read -p "Créer un superutilisateur maintenant? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python manage.py createsuperuser
fi

# Collect static files
echo ""
echo "11. Collecte des fichiers statiques..."
python manage.py collectstatic --noinput --clear
success "Fichiers statiques collectés"

echo ""
echo "========================================="
echo "✅ Installation terminée !"
echo "========================================="
echo ""
echo "🚀 Pour démarrer le serveur:"
echo "   python manage.py runserver"
echo ""
echo "📚 Accès:"
echo "   Interface Web: http://localhost:8000/"
echo "   API Docs:      http://localhost:8000/api/docs/"
echo "   Admin:         http://localhost:8000/admin/"
echo ""
echo "⚙️  Services optionnels:"
echo "   Celery Worker: celery -A config worker -l info"
echo "   Celery Beat:   celery -A config beat -l info"
echo ""
