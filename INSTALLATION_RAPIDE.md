# 🚀 INSTALLATION RAPIDE - Photobooth Growth System

## 📦 Fichiers inclus

✅ install.sh - Script d'installation automatique
✅ scraper_forums.py - Script de scraping des forums
✅ gmb_automation.py - Générateur de posts GMB
✅ dashboard_setup.py - Création du dashboard Google Sheets
✅ requirements.txt - Dépendances Python
✅ .env.template - Template de configuration
✅ README.md - Documentation complète
✅ n8n_workflow.json - Workflow N8N (optionnel)

## ⚡ Installation en 5 étapes

### 1. Upload sur ton VPS

```bash
# Créer le dossier
mkdir -p /home/photobooth-radar/scripts
mkdir -p /home/photobooth-radar/credentials

# Uploader tous les fichiers dans /home/photobooth-radar/
```

### 2. Lancer l'installation

```bash
cd /home/photobooth-radar
chmod +x install.sh
sudo ./install.sh
```

### 3. Configurer les credentials

**A. Telegram Bot**
```bash
# 1. Créer bot avec @BotFather
# 2. Récupérer TOKEN et CHAT_ID
# 3. Éditer .env
nano .env
# Remplir TELEGRAM_BOT_TOKEN et TELEGRAM_CHAT_ID
```

**B. Google Sheets**
```bash
# 1. Créer projet sur console.cloud.google.com
# 2. Activer Google Sheets API
# 3. Créer Service Account et télécharger JSON
# 4. Renommer en google_credentials.json
# 5. Uploader dans credentials/
```

### 4. Déplacer les scripts

```bash
mv scraper_forums.py scripts/
mv gmb_automation.py scripts/
mv dashboard_setup.py scripts/
```

### 5. Créer le dashboard et tester

```bash
# Activer environnement virtuel
cd /home/photobooth-radar
source venv/bin/activate

# Créer dashboard
python scripts/dashboard_setup.py

# Tester scraper
python scripts/scraper_forums.py

# Tester GMB
python scripts/gmb_automation.py
```

### 6. Automatiser avec CRON

```bash
crontab -e

# Ajouter:
*/30 * * * * cd /home/photobooth-radar && ./venv/bin/python scripts/scraper_forums.py >> logs/scraper.log 2>&1
0 9 * * 1 cd /home/photobooth-radar && ./venv/bin/python scripts/gmb_automation.py >> logs/gmb.log 2>&1
```

## ✅ Vérifications

- [ ] Script install.sh exécuté avec succès
- [ ] Fichier .env complété
- [ ] google_credentials.json dans credentials/
- [ ] Dashboard Google Sheets créé
- [ ] Test scraper: leads dans Google Sheets
- [ ] Test GMB: posts générés
- [ ] Alerte Telegram reçue
- [ ] CRON configuré

## 🎯 C'est prêt !

Ton système tourne maintenant 24/7 automatiquement.

**Résultats attendus:**
- 40-70 leads/mois
- 15-25 leads chauds/mois
- 2-4 réservations/mois dès le 1er mois

## 📖 Documentation complète

Lire README.md pour:
- Utilisation détaillée
- Dépannage
- Optimisations
- Évolutions possibles

## 🆘 Besoin d'aide ?

1. Vérifier les logs: `tail -f logs/scraper.log`
2. Consulter README.md
3. Tester manuellement les scripts

## 🚀 Bon growth hacking !
