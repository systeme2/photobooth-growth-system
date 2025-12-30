# 🎯 INSTALLATION RAPIDE - Plugin WordPress

## ✅ CE QUE TU AS REÇU

**Fichier :** `photobooth-growth.zip` (28KB)

**Contenu du plugin :**
- ✅ Dashboard complet avec KPIs temps réel
- ✅ Gestion leads (filtres, tri, visualisation)
- ✅ Posts GMB prêts à publier (6 catégories)
- ✅ Statistiques et graphiques
- ✅ Client API REST sécurisé
- ✅ Synchronisation automatique (CRON)
- ✅ Interface professionnelle et responsive

---

## 🚀 INSTALLATION EN 5 MINUTES

### ÉTAPE 1 : Installer le plugin

**Via l'admin WordPress (recommandé) :**

1. Allez dans **Extensions → Ajouter**
2. Cliquez sur **Téléverser une extension**
3. Sélectionnez `photobooth-growth.zip`
4. Cliquez sur **Installer maintenant**
5. Cliquez sur **Activer**

**Via FTP :**

1. Décompressez `photobooth-growth.zip`
2. Uploadez le dossier `photobooth-growth/` dans `/wp-content/plugins/`
3. Allez dans **Extensions** et activez le plugin

---

### ÉTAPE 2 : Configurer l'API

1. Allez dans **Growth System → Paramètres** (nouveau menu dans l'admin)

2. **Générer une clé API :**
   - Cliquez sur **Générer une clé**
   - Copiez la clé générée (64 caractères)
   - ⚠️ **IMPORTANT** : Garde cette clé, tu en auras besoin pour le VPS

3. **Configurer l'URL de l'API :**
   - Si tu as déjà un VPS Oracle : `http://132.145.xxx.xxx:8000`
   - Si tu as un domaine : `https://api.photobooth-92.fr`
   - Si tu testes en local : `http://localhost:8000`

4. **Sauvegarder :**
   - Cliquez sur **Enregistrer les modifications**

---

### ÉTAPE 3 : Configurer le VPS

**Sur ton VPS Oracle Cloud (ou autre), édite le fichier .env :**

```bash
ssh ubuntu@ton-vps-ip
cd /home/photobooth-radar
nano .env
```

**Ajouter/modifier ces lignes :**

```bash
# API Configuration
API_KEYS=LA_CLE_GENEREE_DANS_WORDPRESS
API_PORT=8000
WORDPRESS_URL=https://ton-site-wordpress.com

# Autres configs déjà présentes...
```

**Redémarrer l'API :**

```bash
sudo systemctl restart photobooth-api

# Ou si systemd pas configuré:
source venv/bin/activate
python api_server.py
```

---

### ÉTAPE 4 : Tester la connexion

1. Retourne dans **Growth System → Paramètres**
2. Scroll jusqu'à la section "Outils"
3. Cliquez sur **Tester la connexion**
4. Tu devrais voir : **"✅ Connexion API réussie !"**

Si erreur ❌ :
- Vérifie que l'API tourne sur le VPS
- Vérifie le firewall (port 8000 ouvert)
- Vérifie l'URL (pas de trailing slash)
- Vérifie la clé API dans le .env du VPS

---

### ÉTAPE 5 : Profiter ! 🎉

C'est tout ! Le plugin est maintenant opérationnel.

**Teste les pages :**

1. **Dashboard** : `Growth System → Dashboard`
   - Tu devrais voir tes stats en temps réel
   - Total leads, leads chauds, score moyen, etc.

2. **Leads** : `Growth System → Leads`
   - Liste complète de tes leads
   - Filtres par score, source, limite
   - Code couleur (rouge = chaud, jaune = tiède)

3. **Posts GMB** : `Growth System → Posts GMB`
   - 6 posts prêts à publier
   - Bouton "Copier" pour chaque post
   - Copie-colle dans GMB

4. **Statistiques** : `Growth System → Statistiques`
   - Graphiques d'évolution
   - Répartition par source
   - Insights

---

## 🔧 UTILISATION QUOTIDIENNE

### Workflow recommandé

**Chaque matin (5 min) :**

1. Ouvre **Dashboard**
2. Vérifie les nouveaux leads chauds
3. Clique sur **Leads** pour voir le détail
4. Réponds aux leads >120 points en priorité

**2-3 fois par semaine :**

1. Ouvre **Posts GMB**
2. Copie un post
3. Va sur Google My Business
4. Crée nouveau post → Colle → Publie
5. Reviens dans WP → Clique "Marquer publié"

**Une fois par semaine :**

1. Ouvre **Statistiques**
2. Analyse les tendances
3. Ajuste ta stratégie si besoin

---

## ⚙️ FONCTIONNALITÉS AVANCÉES

### Actions rapides (Dashboard)

**Lancer Scraping Manuel :**
- Déclenche un scraping immédiat
- Utile si tu veux forcer une update

**Générer Posts GMB :**
- Génère 6 nouveaux posts
- Variés automatiquement

**Actualiser Stats :**
- Recharge les données depuis l'API
- Mise à jour temps réel

### Filtres (Page Leads)

**Score minimum :**
- Afficher seulement leads >100 points
- Focus sur le qualifié

**Source :**
- Filtrer par Mariages.net, Aufeminin, Facebook
- Analyser la performance par canal

**Limite :**
- 10, 20, 50, 100, 200 leads
- Ajuster selon besoin

### Synchronisation auto

Le plugin synchronise automatiquement les leads **toutes les heures** via WP-Cron.

**Vérifier la prochaine sync :**
- Paramètres → Informations système
- Voir "Prochaine sync automatique"

---

## 🐛 PROBLÈMES COURANTS

### "Impossible de récupérer les leads"

**Solutions :**

1. **Vérifier API tourne :**
   ```bash
   curl http://ton-vps:8000/health
   # Doit retourner: {"status":"healthy","timestamp":"..."}
   ```

2. **Vérifier clé API :**
   - WordPress Paramètres → Clé API renseignée ?
   - VPS .env → API_KEYS correspond ?

3. **Vérifier firewall :**
   ```bash
   # Sur VPS Oracle
   sudo iptables -L
   # Port 8000 doit être ouvert
   ```

### "Connexion API échouée"

**Solutions :**

1. **Vérifier URL :**
   - Pas de trailing slash : `http://vps:8000` ✅
   - Pas `http://vps:8000/` ❌

2. **Tester depuis serveur WordPress :**
   ```bash
   # SSH vers serveur WordPress
   curl http://ton-vps:8000/health
   ```

3. **CORS si domaines différents :**
   - VPS .env → WORDPRESS_URL correct ?

### Stats vides

**Solutions :**

1. **Attendre la première sync** (max 1h)
2. **Forcer scraping** : Dashboard → Lancer Scraping
3. **Vérifier Google Sheets** : Leads présents ?

---

## 📊 ARCHITECTURE SYSTÈME

```
┌────────────────────────────────┐
│   WordPress + Plugin           │
│   - Dashboard UI               │
│   - Affichage leads            │
│   - Stats graphiques           │
└────────────┬───────────────────┘
             │ API REST (HTTPS)
             │ Bearer Token Auth
             ↓
┌────────────────────────────────┐
│   VPS (Oracle Cloud Free)      │
│   - Python système complet     │
│   - API FastAPI (port 8000)    │
│   - Scraping 24/7              │
│   - Google Sheets sync         │
└────────────────────────────────┘
```

**Communication :**
- WordPress → VPS : API REST (GET /api/leads, etc.)
- VPS → Google Sheets : Direct via credentials
- CRON WordPress : Sync automatique toutes les heures

---

## 🔐 SÉCURITÉ

### En développement

- ✅ HTTP OK temporairement
- ✅ IP:8000 acceptable

### En production

- ⚠️ **TOUJOURS HTTPS** : Configure Let's Encrypt
- ⚠️ **Clé API forte** : 64+ caractères aléatoires
- ⚠️ **Firewall** : Limite accès à l'API

**Configurer HTTPS sur VPS :**

```bash
sudo apt install nginx certbot python3-certbot-nginx
sudo certbot --nginx -d api.photobooth-92.fr
```

---

## 📈 MÉTRIQUES À SUIVRE

### Dashboard

- **Total Leads** : Objectif >100/mois
- **Leads Chauds** : Objectif >30/mois
- **Score Moyen** : Objectif >80
- **Leads Aujourd'hui** : Tendance quotidienne

### Taux de conversion

- **Leads → Contacts** : 20-30%
- **Contacts → Réservations** : 15-25%
- **Total Leads → Résa** : 5-8%

**Exemple :**
- 100 leads/mois
- 25 contacts établis
- 5-8 réservations

---

## 🎯 CHECKLIST SUCCÈS

- [ ] Plugin installé et activé
- [ ] API URL configurée
- [ ] Clé API générée et configurée
- [ ] Test connexion ✅ réussi
- [ ] Dashboard affiche des stats
- [ ] Page Leads affiche des données
- [ ] Posts GMB disponibles
- [ ] Statistiques avec graphiques
- [ ] Sync automatique configurée

**Si tous ✅ → Félicitations ! Tu es prêt ! 🎉**

---

## 📞 BESOIN D'AIDE ?

**Vérifications système :**
- Growth System → Paramètres → Informations système

**Logs :**
- WordPress : `/wp-content/debug.log`
- VPS : `/home/photobooth-radar/logs/*.log`

**Test API manuel :**
```bash
curl -H "Authorization: Bearer TA_CLE_API" \
  http://ton-vps:8000/api/stats
```

---

## 🚀 PROCHAINES ÉTAPES

1. **Utilise le système** pendant 1 semaine
2. **Analyse les résultats** (Stats page)
3. **Optimise les réponses** (Templates)
4. **Scale progressivement**

**Modules Bonus disponibles :**
- Facebook Groups Bot
- B2B Outreach
- Instagram Automation
- AI Response Generator
- Competitor Monitoring

→ Voir `MODULES_BONUS_GUIDE.md` pour les activer

---

## ✅ C'EST PARTI !

Tu as maintenant :
- ✅ Plugin WordPress professionnel
- ✅ Dashboard complet
- ✅ Connexion API sécurisée
- ✅ Sync automatique
- ✅ Interface user-friendly

**Bon growth hacking ! 🚀📸**
