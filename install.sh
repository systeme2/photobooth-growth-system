#!/bin/bash

# ============================================
# INSTALLATION AUTOMATIQUE
# Système Growth Hacking Photobooth-92
# ============================================

echo "🚀 Début de l'installation..."
echo ""

# Couleurs pour les messages
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Vérification des droits sudo
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}❌ Ce script doit être exécuté avec sudo${NC}"
    exit 1
fi

# Mise à jour du système
echo -e "${BLUE}📦 Mise à jour du système...${NC}"
apt update && apt upgrade -y

# Installation des dépendances système
echo -e "${BLUE}📦 Installation des dépendances système...${NC}"
apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    chromium-browser \
    chromium-chromedriver \
    git \
    curl \
    wget \
    nano \
    cron

# Création de l'utilisateur et du dossier projet
echo -e "${BLUE}📁 Création du dossier projet...${NC}"
PROJECT_DIR="/home/photobooth-radar"
mkdir -p $PROJECT_DIR
cd $PROJECT_DIR

# Création de l'environnement virtuel Python
echo -e "${BLUE}🐍 Création de l'environnement virtuel Python...${NC}"
python3 -m venv venv
source venv/bin/activate

# Installation des packages Python
echo -e "${BLUE}📚 Installation des librairies Python...${NC}"
pip install --upgrade pip

cat > requirements.txt << 'EOF'
playwright==1.40.0
selenium==4.15.2
beautifulsoup4==4.12.2
requests==2.31.0
pandas==2.1.3
gspread==5.12.0
oauth2client==4.1.3
python-telegram-bot==20.7
openai==1.3.7
lxml==4.9.3
fake-useragent==1.4.0
python-dotenv==1.0.0
schedule==1.2.0
pytz==2023.3
EOF

pip install -r requirements.txt
playwright install chromium

# Création de la structure des dossiers
echo -e "${BLUE}📂 Création de la structure des dossiers...${NC}"
mkdir -p logs
mkdir -p data
mkdir -p credentials
mkdir -p config
mkdir -p scripts

# Création du fichier .env template
echo -e "${BLUE}⚙️ Création du fichier de configuration...${NC}"
cat > .env << 'EOF'
# Configuration Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_telegram_chat_id_here

# Configuration OpenAI (optionnel)
OPENAI_API_KEY=your_openai_api_key_here

# Configuration Google Sheets
GOOGLE_SHEET_NAME=Photobooth_Leads

# Configuration générale
SCRAPING_INTERVAL_MINUTES=30
MIN_LEAD_SCORE=60
HOT_LEAD_SCORE=120

# URLs des forums
MARIAGES_NET_URL=https://www.mariages.net/forum/animation--f9523
AUFEMININ_URL=https://mariage.aufeminin.com/forum/mariage-f2.html

# Localisation
TARGET_LOCATIONS=92,hauts-de-seine,île-de-france,idf,paris,nanterre,boulogne,courbevoie,neuilly
BUSINESS_NAME=Photobooth-92
BUSINESS_WEBSITE=https://photobooth-92.fr
BUSINESS_PHONE=0612345678
EOF

echo -e "${GREEN}✅ Structure de base créée${NC}"
echo ""
echo -e "${YELLOW}⚠️ IMPORTANT: Édite le fichier .env avec tes vraies credentials:${NC}"
echo -e "   nano $PROJECT_DIR/.env"
echo ""

# Création d'un fichier README
cat > README.md << 'EOF'
# Système Growth Hacking Photobooth-92

## Installation

1. Éditer le fichier `.env` avec vos credentials
2. Placer le fichier `google_credentials.json` dans le dossier `credentials/`
3. Lancer les scripts de test
4. Configurer le CRON

## Structure

```
/home/photobooth-radar/
├── venv/                    # Environnement virtuel Python
├── scripts/                 # Scripts Python
│   ├── scraper_forums.py
│   ├── gmb_automation.py
│   └── dashboard_setup.py
├── logs/                    # Logs d'exécution
├── data/                    # Données temporaires
├── credentials/             # Fichiers credentials
├── config/                  # Fichiers de configuration
├── .env                     # Variables d'environnement
└── requirements.txt         # Dépendances Python
```

## Commandes

### Activer l'environnement virtuel
```bash
cd /home/photobooth-radar
source venv/bin/activate
```

### Lancer le scraper manuellement
```bash
python scripts/scraper_forums.py
```

### Voir les logs
```bash
tail -f logs/scraper.log
```

### Configurer le CRON
```bash
crontab -e
# Ajouter: */30 * * * * cd /home/photobooth-radar && ./venv/bin/python scripts/scraper_forums.py >> logs/scraper.log 2>&1
```

## Configuration Telegram

1. Créer un bot: parler à @BotFather sur Telegram
2. Commande: `/newbot`
3. Récupérer le TOKEN
4. Envoyer un message à votre bot
5. Visiter: `https://api.telegram.org/bot<TOKEN>/getUpdates`
6. Récupérer le CHAT_ID
7. Mettre à jour le fichier `.env`

## Configuration Google Sheets

1. Aller sur: https://console.cloud.google.com/
2. Créer un projet
3. Activer Google Sheets API
4. Créer un Service Account
5. Télécharger le JSON
6. Renommer en `google_credentials.json`
7. Placer dans `credentials/`

## Support

Pour toute question, contacter Omar.
EOF

echo -e "${GREEN}✅ Installation terminée!${NC}"
echo ""
echo -e "${BLUE}📋 Prochaines étapes:${NC}"
echo "1. Éditer le fichier .env: nano $PROJECT_DIR/.env"
echo "2. Ajouter google_credentials.json dans credentials/"
echo "3. Uploader les scripts Python dans scripts/"
echo "4. Tester: cd $PROJECT_DIR && source venv/bin/activate"
echo "5. Lancer: python scripts/scraper_forums.py"
echo ""
echo -e "${GREEN}🎉 Prêt à démarrer!${NC}"
