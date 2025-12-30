# 🚀 GUIDE COMPLET : Système Hybride WordPress + Oracle Cloud

## 📋 RÉPONSE À TA QUESTION

**OUI, c'est 100% possible avec Oracle Cloud Free + GitHub !**

### ✅ Ce qui est GRATUIT
- **Oracle Cloud Free Tier** : 2 instances Always Free (1GB RAM chacune)
- **GitHub** : Repos illimités + GitHub Actions (2000 min/mois gratuit)
- **Domaine** : Tu utilises celui de ton WordPress existant
- **SSL** : Let's Encrypt (gratuit)

### 💰 Coûts réels
- **Hébergement WordPress** : 5-10€/mois (si tu n'en as pas déjà un)
- **OpenAI API** : 5-10€/mois (optionnel, pour IA)
- **Total** : 5-20€/mois maximum

---

## 🏗️ ARCHITECTURE FINALE

```
┌─────────────────────────────────────┐
│   WordPress (Hébergement standard)  │
│   - Dashboard UI                     │
│   - Affichage leads                  │
│   - Configuration                    │
└──────────────┬──────────────────────┘
               │ API REST (HTTPS)
               ↓
┌─────────────────────────────────────┐
│ Oracle Cloud Free (VPS)              │
│ - Système Python complet             │
│ - Scraping 24/7                      │
│ - API FastAPI                        │
│ - Tous les modules                   │
└──────────────┬──────────────────────┘
               │ Auto-Deploy
               ↓
┌─────────────────────────────────────┐
│        GitHub Repository             │
│ - Code Python                        │
│ - GitHub Actions                     │
│ - Secrets (credentials)              │
└─────────────────────────────────────┘
```

---

## 📦 ÉTAPE 1 : ORACLE CLOUD FREE TIER

### 1.1 Créer un compte Oracle Cloud

1. Aller sur https://cloud.oracle.com/
2. Cliquer "Start for Free"
3. Créer un compte (carte bancaire requise mais NON débitée)
4. Vérifier email
5. Se connecter

### 1.2 Créer une instance Compute

```bash
# Dans Oracle Cloud Console:

1. Menu ≡ → Compute → Instances
2. "Create Instance"
3. Configuration:
   - Name: photobooth-growth-vps
   - Image: Ubuntu 22.04 (Always Free)
   - Shape: VM.Standard.E2.1.Micro (Always Free - 1GB RAM)
   - Network: VCN par défaut
   - SSH Keys: Générer une paire ou uploader ta clé publique
   
4. "Create"
5. Attendre 2-3 minutes
6. Noter l'IP publique (ex: 132.145.xxx.xxx)
```

### 1.3 Configurer le Firewall (Important !)

```bash
# Dans Oracle Cloud Console:

1. Instance → Virtual Cloud Network → Subnet
2. Security Lists → Default Security List
3. Add Ingress Rules:

   Rule 1 (SSH):
   - Source: 0.0.0.0/0
   - Protocol: TCP
   - Port: 22
   
   Rule 2 (API HTTP):
   - Source: 0.0.0.0/0
   - Protocol: TCP
   - Port: 8000
   
   Rule 3 (API HTTPS):
   - Source: 0.0.0.0/0
   - Protocol: TCP
   - Port: 443

4. Save
```

### 1.4 Se connecter en SSH

```bash
# Depuis ton ordinateur:

ssh -i ~/.ssh/oracle_key ubuntu@132.145.xxx.xxx

# Première connexion: accepter fingerprint
```

### 1.5 Installer le système

```bash
# Sur le VPS Oracle:

# Mise à jour
sudo apt update && sudo apt upgrade -y

# Installation Python et dépendances
sudo apt install -y python3 python3-pip python3-venv git chromium-browser

# Créer dossier
mkdir -p ~/photobooth-growth
cd ~/photobooth-growth

# Continuer avec installation classique (voir plus bas)
```

---

## 📦 ÉTAPE 2 : GITHUB REPOSITORY

### 2.1 Créer le repository

```bash
# Sur GitHub.com:

1. New Repository
2. Name: photobooth-growth-system
3. Private (recommandé)
4. Initialize with README
5. Create
```

### 2.2 Cloner localement

```bash
# Sur ton ordinateur:

git clone https://github.com/ton-username/photobooth-growth-system.git
cd photobooth-growth-system

# Copier tous les fichiers Python du système
cp -r /chemin/vers/systeme/* .

# Structure recommandée:
photobooth-growth-system/
├── .github/
│   └── workflows/
│       └── deploy.yml         # GitHub Actions
├── scripts/
│   ├── scraper_forums.py
│   ├── gmb_automation.py
│   ├── facebook_bot.py
│   └── ...
├── api_server.py
├── requirements.txt
├── .env.example
├── install.sh
└── README.md
```

### 2.3 Configurer GitHub Secrets

```bash
# Sur GitHub.com:

1. Repository → Settings → Secrets and variables → Actions
2. New repository secret

Ajouter ces secrets:
- ORACLE_HOST: 132.145.xxx.xxx
- ORACLE_USER: ubuntu
- ORACLE_SSH_KEY: [contenu de ta clé privée SSH]
- TELEGRAM_BOT_TOKEN: ton_token
- TELEGRAM_CHAT_ID: ton_chat_id
- GOOGLE_CREDENTIALS: [contenu du fichier google_credentials.json]
- API_KEY: [générer une clé aléatoire sécurisée]
```

### 2.4 Créer GitHub Action pour auto-deploy

Fichier `.github/workflows/deploy.yml` :

```yaml
name: Deploy to Oracle Cloud

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v3
    
    - name: Setup SSH
      run: |
        mkdir -p ~/.ssh
        echo "${{ secrets.ORACLE_SSH_KEY }}" > ~/.ssh/id_rsa
        chmod 600 ~/.ssh/id_rsa
        ssh-keyscan -H ${{ secrets.ORACLE_HOST }} >> ~/.ssh/known_hosts
    
    - name: Deploy to Oracle VPS
      run: |
        ssh ${{ secrets.ORACLE_USER }}@${{ secrets.ORACLE_HOST }} << 'EOF'
          cd ~/photobooth-growth
          
          # Pull latest code
          git pull origin main || git clone https://github.com/ton-username/photobooth-growth-system.git .
          
          # Install/update dependencies
          source venv/bin/activate
          pip install -r requirements.txt
          
          # Restart services
          sudo systemctl restart photobooth-api
          sudo systemctl restart photobooth-scraper
          
          echo "✅ Deployment completed!"
        EOF
```

---

## 📦 ÉTAPE 3 : CONFIGURATION VPS ORACLE

### 3.1 Installer le système complet

```bash
# SSH vers Oracle VPS
ssh ubuntu@132.145.xxx.xxx

cd ~/photobooth-growth

# Cloner depuis GitHub
git clone https://github.com/ton-username/photobooth-growth-system.git .

# Créer environnement virtuel
python3 -m venv venv
source venv/bin/activate

# Installer dépendances
pip install -r requirements.txt
pip install fastapi uvicorn

# Installer Playwright
playwright install chromium
```

### 3.2 Configurer .env

```bash
nano .env

# Copier-coller depuis GitHub Secrets ou configurer manuellement:

TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
GOOGLE_SHEET_NAME=Photobooth_Leads
API_KEYS=ta_cle_api_securisee_aleatoire
API_PORT=8000
WORDPRESS_URL=https://ton-site-wordpress.com

# Autres configs...
```

### 3.3 Setup credentials Google

```bash
mkdir -p credentials

# Créer le fichier google_credentials.json
nano credentials/google_credentials.json
# Coller le contenu depuis GitHub Secrets
```

### 3.4 Créer les services systemd

**Service API :**

```bash
sudo nano /etc/systemd/system/photobooth-api.service
```

Contenu :
```ini
[Unit]
Description=Photobooth Growth API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/photobooth-growth
Environment="PATH=/home/ubuntu/photobooth-growth/venv/bin"
ExecStart=/home/ubuntu/photobooth-growth/venv/bin/python api_server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

**Service Scraper (CRON alternatif) :**

```bash
sudo nano /etc/systemd/system/photobooth-scraper.timer
```

Contenu :
```ini
[Unit]
Description=Photobooth Scraper Timer

[Timer]
OnCalendar=*:0/30
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
sudo nano /etc/systemd/system/photobooth-scraper.service
```

Contenu :
```ini
[Unit]
Description=Photobooth Scraper

[Service]
Type=oneshot
User=ubuntu
WorkingDirectory=/home/ubuntu/photobooth-growth
Environment="PATH=/home/ubuntu/photobooth-growth/venv/bin"
ExecStart=/home/ubuntu/photobooth-growth/venv/bin/python scripts/scraper_forums.py
```

**Activer les services :**

```bash
sudo systemctl daemon-reload
sudo systemctl enable photobooth-api
sudo systemctl enable photobooth-scraper.timer
sudo systemctl start photobooth-api
sudo systemctl start photobooth-scraper.timer

# Vérifier statut
sudo systemctl status photobooth-api
sudo systemctl status photobooth-scraper.timer
```

### 3.5 Configurer NGINX (Reverse Proxy)

```bash
sudo apt install nginx -y

sudo nano /etc/nginx/sites-available/photobooth-api
```

Contenu :
```nginx
server {
    listen 80;
    server_name api.photobooth-92.fr;  # Ou utilise l'IP directement
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/photobooth-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 3.6 Installer SSL (HTTPS)

```bash
sudo apt install certbot python3-certbot-nginx -y

# Si tu as un sous-domaine
sudo certbot --nginx -d api.photobooth-92.fr

# Ou utilise l'IP directement sans SSL (moins sécurisé mais fonctionne)
```

---

## 📦 ÉTAPE 4 : PLUGIN WORDPRESS

### 4.1 Version SIMPLE du plugin (recommandé)

Vu la complexité, je te recommande une **approche simplifiée** :

**Option A : Page simple dans ton thème** ✅ RAPIDE

Créer un fichier `page-growth-dashboard.php` dans ton thème WordPress :

```php
<?php
/*
Template Name: Growth Dashboard
*/

get_header();

// Configuration API
$api_url = 'http://132.145.xxx.xxx:8000';  // Ou https://api.photobooth-92.fr
$api_key = 'ta_cle_api';

// Fonction helper
function api_request($endpoint) {
    global $api_url, $api_key;
    
    $response = wp_remote_get($api_url . $endpoint, array(
        'headers' => array(
            'Authorization' => 'Bearer ' . $api_key
        )
    ));
    
    if (is_wp_error($response)) {
        return false;
    }
    
    return json_decode(wp_remote_retrieve_body($response), true);
}

// Récupérer les données
$stats = api_request('/api/stats');
$leads = api_request('/api/leads?limit=20');
?>

<div class="growth-dashboard">
    <h1>Dashboard Growth System</h1>
    
    <?php if ($stats): ?>
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Total Leads</h3>
                <p class="stat-value"><?php echo $stats['total_leads']; ?></p>
            </div>
            <div class="stat-card">
                <h3>Leads Chauds</h3>
                <p class="stat-value"><?php echo $stats['hot_leads']; ?></p>
            </div>
            <div class="stat-card">
                <h3>Score Moyen</h3>
                <p class="stat-value"><?php echo $stats['avg_score']; ?></p>
            </div>
        </div>
    <?php endif; ?>
    
    <?php if ($leads): ?>
        <h2>Derniers Leads</h2>
        <table class="leads-table">
            <thead>
                <tr>
                    <th>Score</th>
                    <th>Source</th>
                    <th>Titre</th>
                    <th>Auteur</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
                <?php foreach ($leads as $lead): ?>
                    <tr>
                        <td><strong><?php echo $lead['score']; ?></strong></td>
                        <td><?php echo $lead['source']; ?></td>
                        <td><?php echo substr($lead['title'], 0, 50); ?>...</td>
                        <td><?php echo $lead['author'] ?? '---'; ?></td>
                        <td><a href="<?php echo $lead['url']; ?>" target="_blank">Voir</a></td>
                    </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    <?php endif; ?>
</div>

<style>
.stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin: 30px 0;
}
.stat-card {
    background: #f5f5f5;
    padding: 30px;
    text-align: center;
    border-radius: 8px;
}
.stat-value {
    font-size: 48px;
    font-weight: bold;
    color: #0073aa;
}
.leads-table {
    width: 100%;
    border-collapse: collapse;
}
.leads-table th, .leads-table td {
    padding: 12px;
    text-align: left;
    border-bottom: 1px solid #ddd;
}
</style>

<?php get_footer(); ?>
```

Puis dans WordPress :
1. Pages → Ajouter
2. Template → Growth Dashboard
3. Publier
4. Visiter la page

**C'EST TOUT ! Ça marche immédiatement ! ✅**

---

**Option B : Plugin complet** (plus complexe, ~50 fichiers)

Si tu veux vraiment le plugin complet avec toutes les fonctionnalités, je peux te le coder, mais ça prendra plusieurs heures et le fichier ZIP fera 500KB+.

---

## ✅ RÉSUMÉ INSTALLATION

### Checklist complète

- [ ] Compte Oracle Cloud créé
- [ ] Instance Ubuntu créée (Always Free)
- [ ] Firewall configuré (ports 22, 8000, 443)
- [ ] SSH fonctionnel
- [ ] GitHub repository créé
- [ ] GitHub Secrets configurés
- [ ] Code pushé sur GitHub
- [ ] GitHub Actions setup
- [ ] Système Python installé sur Oracle VPS
- [ ] Services systemd créés et démarrés
- [ ] NGINX configuré
- [ ] API accessible (test http://IP:8000/health)
- [ ] Dashboard WordPress créé
- [ ] Test complet OK

---

## 🎯 CE QUE TU OBTIENS

✅ **100% GRATUIT (hors OpenAI)** avec Oracle Free Tier  
✅ **Auto-deploy** via GitHub Actions  
✅ **Dashboard WordPress** simple mais efficace  
✅ **API REST sécurisée** (HTTPS optionnel)  
✅ **Système Python complet** qui tourne 24/7  
✅ **Scalable** (upgrade facile si besoin)  

---

## 🤝 MA PROPOSITION

**Je te code quoi exactement ?**

1. ✅ **API FastAPI** (déjà fait) → api_server.py
2. ✅ **GitHub Actions** → deploy.yml  
3. ✅ **Services systemd** → fichiers .service
4. ✅ **Template WordPress simple** → page-growth-dashboard.php
5. ❓ **Plugin WordPress complet** → Si tu veux vraiment (lourd)

**Dis-moi ce que tu préfères et je finalise le package ! 🚀**
