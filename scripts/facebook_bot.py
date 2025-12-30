#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Facebook Groups Bot - Auto-join & Engagement
Détecte et engage automatiquement sur les groupes Facebook pertinents
"""

import os
import re
import time
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict

# Imports
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    import requests
    from dotenv import load_dotenv
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
except ImportError as e:
    print(f"❌ Erreur import: {e}")
    exit(1)

# Configuration
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(BASE_DIR / 'logs' / 'facebook_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class FacebookGroupsBot:
    """Bot pour Facebook Groups"""
    
    def __init__(self):
        self.email = os.getenv('FACEBOOK_EMAIL')
        self.password = os.getenv('FACEBOOK_PASSWORD')
        self.business_name = os.getenv('BUSINESS_NAME', 'Photobooth-92')
        self.website = os.getenv('BUSINESS_WEBSITE', 'https://photobooth-92.fr')
        
        # Keywords de recherche
        self.search_keywords = [
            'mariage île-de-france',
            'mariage hauts-de-seine',
            'mariage 92',
            'organisation mariage paris',
            'animation mariage idf',
            'événement île-de-france',
            'fête anniversaire 92'
        ]
        
        # Keywords dans les posts
        self.post_keywords = [
            'photobooth', 'photo booth', 'borne photo',
            'animation', 'recommandation', 'conseil',
            'cherche', 'besoin', 'qui connait'
        ]
        
        # Groupes cibles (à remplir)
        self.target_groups = []
        
        # État
        self.groups_joined = []
        self.posts_found = []
        
        logger.info("🤖 FacebookGroupsBot initialisé")
    
    def login(self, page):
        """Connexion à Facebook"""
        logger.info("🔐 Connexion à Facebook...")
        
        try:
            page.goto('https://www.facebook.com/login', timeout=30000)
            time.sleep(2)
            
            # Remplir email
            page.fill('input[name="email"]', self.email)
            time.sleep(0.5)
            
            # Remplir mot de passe
            page.fill('input[name="pass"]', self.password)
            time.sleep(0.5)
            
            # Cliquer sur login
            page.click('button[name="login"]')
            time.sleep(5)
            
            # Vérifier connexion
            if 'login' in page.url:
                logger.error("❌ Échec de connexion - vérifier identifiants")
                return False
            
            logger.info("✅ Connexion réussie")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur connexion: {e}")
            return False
    
    def search_groups(self, page, keyword: str) -> List[str]:
        """Rechercher des groupes Facebook"""
        logger.info(f"🔍 Recherche de groupes: {keyword}")
        
        groups = []
        
        try:
            # URL de recherche
            search_url = f"https://www.facebook.com/search/groups/?q={keyword.replace(' ', '%20')}"
            page.goto(search_url, timeout=30000)
            time.sleep(3)
            
            # Scroll pour charger plus de résultats
            for _ in range(3):
                page.evaluate("window.scrollBy(0, 1000)")
                time.sleep(2)
            
            # Extraire les liens de groupes
            group_links = page.query_selector_all('a[href*="/groups/"]')
            
            for link in group_links[:10]:  # Limite à 10 groupes par keyword
                try:
                    href = link.get_attribute('href')
                    
                    # Nettoyer l'URL
                    if '/groups/' in href:
                        group_url = href.split('?')[0]
                        
                        # Éviter les doublons
                        if group_url not in groups and group_url not in self.target_groups:
                            groups.append(group_url)
                            logger.info(f"  ✓ Groupe trouvé: {group_url}")
                
                except Exception as e:
                    continue
            
            logger.info(f"✅ {len(groups)} nouveaux groupes trouvés")
            return groups
            
        except Exception as e:
            logger.error(f"❌ Erreur recherche groupes: {e}")
            return []
    
    def join_group(self, page, group_url: str) -> bool:
        """Rejoindre un groupe Facebook"""
        logger.info(f"➕ Tentative de rejoindre: {group_url}")
        
        try:
            page.goto(group_url, timeout=30000)
            time.sleep(3)
            
            # Chercher le bouton "Rejoindre"
            join_selectors = [
                'div[aria-label*="Rejoindre"]',
                'div[aria-label*="Join"]',
                'span:has-text("Rejoindre")',
                'span:has-text("Join")'
            ]
            
            for selector in join_selectors:
                try:
                    join_button = page.query_selector(selector)
                    if join_button:
                        join_button.click()
                        time.sleep(2)
                        
                        # Si questions à répondre
                        submit_button = page.query_selector('div[aria-label*="Envoyer"]')
                        if submit_button:
                            # Répondre aux questions si présentes
                            # (À personnaliser selon les questions courantes)
                            logger.info("  ℹ️ Questions détectées - à répondre manuellement")
                        
                        self.groups_joined.append({
                            'url': group_url,
                            'joined_at': datetime.now().isoformat()
                        })
                        
                        logger.info(f"  ✅ Groupe rejoint!")
                        return True
                
                except Exception as e:
                    continue
            
            logger.warning(f"  ⚠️ Bouton rejoindre non trouvé")
            return False
            
        except Exception as e:
            logger.error(f"  ❌ Erreur rejoindre groupe: {e}")
            return False
    
    def monitor_group_posts(self, page, group_url: str) -> List[Dict]:
        """Surveiller les nouveaux posts d'un groupe"""
        logger.info(f"👀 Monitoring posts: {group_url}")
        
        posts = []
        
        try:
            page.goto(group_url, timeout=30000)
            time.sleep(3)
            
            # Scroll pour charger les posts
            for _ in range(3):
                page.evaluate("window.scrollBy(0, 800)")
                time.sleep(2)
            
            # Extraire les posts
            post_elements = page.query_selector_all('div[role="article"]')
            
            logger.info(f"  📊 {len(post_elements)} posts trouvés")
            
            for post_elem in post_elements[:20]:  # Limite à 20 posts
                try:
                    # Extraire texte du post
                    text_elem = post_elem.query_selector('div[data-ad-preview="message"]')
                    if not text_elem:
                        text_elem = post_elem.query_selector('div[dir="auto"]')
                    
                    if not text_elem:
                        continue
                    
                    post_text = text_elem.inner_text().lower()
                    
                    # Vérifier si keywords présents
                    has_keyword = any(kw in post_text for kw in self.post_keywords)
                    
                    if not has_keyword:
                        continue
                    
                    # Extraire auteur
                    author_elem = post_elem.query_selector('a[role="link"] strong')
                    author = author_elem.inner_text() if author_elem else "Inconnu"
                    
                    # Extraire lien du post
                    post_link_elem = post_elem.query_selector('a[href*="/posts/"], a[href*="/permalink/"]')
                    post_url = post_link_elem.get_attribute('href') if post_link_elem else ""
                    
                    if post_url and not post_url.startswith('http'):
                        post_url = f"https://www.facebook.com{post_url}"
                    
                    # Score du post
                    score = self.score_post(post_text)
                    
                    if score >= 30:  # Seuil minimum
                        post = {
                            'group_url': group_url,
                            'post_url': post_url,
                            'author': author,
                            'text': post_text[:500],
                            'score': score,
                            'detected_at': datetime.now().isoformat()
                        }
                        
                        posts.append(post)
                        logger.info(f"  🎯 Post qualifié (Score: {score}): {author}")
                
                except Exception as e:
                    logger.debug(f"  ⚠️ Erreur extraction post: {e}")
                    continue
            
            logger.info(f"✅ {len(posts)} posts qualifiés trouvés")
            return posts
            
        except Exception as e:
            logger.error(f"❌ Erreur monitoring: {e}")
            return []
    
    def score_post(self, text: str) -> int:
        """Scorer un post Facebook"""
        score = 0
        
        # Keywords photobooth
        if any(kw in text for kw in ['photobooth', 'photo booth', 'borne photo']):
            score += 40
        
        # Intent
        if any(kw in text for kw in ['cherche', 'besoin', 'recherche', 'recommandation']):
            score += 30
        
        # Localisation
        if any(kw in text for kw in ['92', 'hauts-de-seine', 'île-de-france', 'idf', 'paris']):
            score += 30
        
        # Événement
        if any(kw in text for kw in ['mariage', 'anniversaire', 'fête', 'événement']):
            score += 20
        
        # Date
        if re.search(r'\d{1,2}[/-]\d{1,2}|janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre', text):
            score += 20
        
        # Budget
        if re.search(r'\d+\s*€|budget', text):
            score += 20
        
        # Urgence
        if any(kw in text for kw in ['urgent', 'rapidement', 'vite', 'bientôt']):
            score += 15
        
        return score
    
    def generate_response(self, post: Dict) -> str:
        """Générer une réponse pour un post"""
        text = post['text']
        
        # Réponse courte et naturelle
        responses = [
            f"Bonjour ! Je propose des photobooths pour événements en Île-de-France. N'hésitez pas si vous voulez des infos ! 😊 {self.website}",
            
            f"Hello ! Si vous cherchez un photobooth, je peux vous aider ! Location en IDF avec props et impressions illimitées. {self.website}",
            
            f"Bonjour ! Je suis prestataire photobooth en Île-de-France. Dispo pour échanger si besoin ! 📸 {self.website}",
            
            f"Coucou ! Je loue des photobooths en IDF si ça peut aider. Belle journée ! {self.website}"
        ]
        
        # Réponse plus détaillée si score élevé
        if post['score'] >= 80:
            detailed_response = f"""Bonjour {post['author']} !

Je propose des photobooths premium pour événements en Île-de-France. 

Notre formule inclut :
✅ Photos illimitées
✅ Impressions instantanées
✅ Accessoires variés
✅ Livre d'or digital

Vous pouvez voir nos prestations ici : {self.website}

Disponible pour échanger ! 📸"""
            
            return detailed_response
        
        return responses[hash(post['post_url']) % len(responses)]
    
    def comment_on_post(self, page, post: Dict) -> bool:
        """Commenter un post"""
        logger.info(f"💬 Commentaire sur post (Score: {post['score']})")
        
        try:
            if not post['post_url']:
                logger.warning("  ⚠️ Pas d'URL de post")
                return False
            
            page.goto(post['post_url'], timeout=30000)
            time.sleep(3)
            
            # Trouver la zone de commentaire
            comment_selectors = [
                'div[aria-label*="Écrire un commentaire"]',
                'div[aria-label*="Write a comment"]',
                'div[contenteditable="true"]'
            ]
            
            for selector in comment_selectors:
                try:
                    comment_box = page.query_selector(selector)
                    if comment_box:
                        # Générer réponse
                        response = self.generate_response(post)
                        
                        # Écrire commentaire
                        comment_box.click()
                        time.sleep(0.5)
                        comment_box.fill(response)
                        time.sleep(1)
                        
                        # Envoyer (Entrée)
                        page.keyboard.press('Enter')
                        time.sleep(2)
                        
                        logger.info(f"  ✅ Commentaire posté!")
                        
                        # Sauvegarder
                        post['commented'] = True
                        post['commented_at'] = datetime.now().isoformat()
                        post['response'] = response
                        
                        return True
                
                except Exception as e:
                    continue
            
            logger.warning("  ⚠️ Zone commentaire non trouvée")
            return False
            
        except Exception as e:
            logger.error(f"  ❌ Erreur commentaire: {e}")
            return False
    
    def save_to_sheets(self):
        """Sauvegarder dans Google Sheets"""
        if not self.posts_found:
            return
        
        logger.info(f"💾 Sauvegarde de {len(self.posts_found)} posts...")
        
        try:
            creds_path = BASE_DIR / 'credentials' / 'google_credentials.json'
            
            if not creds_path.exists():
                logger.warning("⚠️ Credentials Google non trouvées")
                return
            
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            creds = ServiceAccountCredentials.from_json_keyfile_name(str(creds_path), scope)
            client = gspread.authorize(creds)
            
            sheet_name = os.getenv('GOOGLE_SHEET_NAME', 'Photobooth_Leads')
            
            try:
                spreadsheet = client.open(sheet_name)
                
                # Créer ou ouvrir sheet Facebook
                try:
                    sheet = spreadsheet.worksheet('📱 Facebook Groups')
                except:
                    sheet = spreadsheet.add_worksheet('📱 Facebook Groups', rows=100, cols=10)
                    headers = [
                        'Date Détection', 'Groupe', 'Post URL', 'Auteur',
                        'Texte', 'Score', 'Commenté', 'Date Commentaire', 'Réponse'
                    ]
                    sheet.append_row(headers)
                
                # Ajouter les posts
                for post in self.posts_found:
                    row = [
                        post['detected_at'],
                        post['group_url'],
                        post['post_url'],
                        post['author'],
                        post['text'][:500],
                        post['score'],
                        'Oui' if post.get('commented') else 'Non',
                        post.get('commented_at', ''),
                        post.get('response', '')
                    ]
                    sheet.append_row(row)
                
                logger.info("✅ Données sauvegardées dans Google Sheets")
                
            except Exception as e:
                logger.error(f"❌ Erreur ouverture sheet: {e}")
        
        except Exception as e:
            logger.error(f"❌ Erreur Google Sheets: {e}")
    
    def send_telegram_alert(self, posts: List[Dict]):
        """Alerte Telegram pour nouveaux posts"""
        if not posts:
            return
        
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        chat_id = os.getenv('TELEGRAM_CHAT_ID')
        
        if not bot_token or not chat_id:
            return
        
        logger.info(f"📱 Envoi alerte Telegram...")
        
        hot_posts = [p for p in posts if p['score'] >= 80]
        
        message = f"📱 *{len(posts)} POST(S) FACEBOOK DÉTECTÉ(S)!*\n\n"
        
        if hot_posts:
            message += f"🔥 Dont {len(hot_posts)} posts chauds (≥80 pts)\n\n"
        
        for post in posts[:5]:
            message += f"📊 Score: *{post['score']}*\n"
            message += f"👤 {post['author']}\n"
            message += f"📝 {post['text'][:100]}...\n"
            message += f"🔗 {post['post_url']}\n"
            message += f"{'─' * 30}\n\n"
        
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        data = {
            'chat_id': chat_id,
            'text': message,
            'parse_mode': 'Markdown',
            'disable_web_page_preview': True
        }
        
        try:
            response = requests.post(url, data=data, timeout=10)
            if response.status_code == 200:
                logger.info("✅ Alerte Telegram envoyée")
        except Exception as e:
            logger.error(f"❌ Erreur Telegram: {e}")
    
    def run_discovery(self):
        """Mode découverte : rechercher et rejoindre des groupes"""
        logger.info("=" * 60)
        logger.info("🔍 MODE DÉCOUVERTE - Recherche de groupes")
        logger.info("=" * 60)
        
        if not self.email or not self.password:
            logger.error("❌ FACEBOOK_EMAIL et FACEBOOK_PASSWORD requis dans .env")
            return
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)  # headless=False pour voir
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = context.new_page()
            
            # Connexion
            if not self.login(page):
                browser.close()
                return
            
            # Recherche de groupes
            all_groups = []
            for keyword in self.search_keywords:
                groups = self.search_groups(page, keyword)
                all_groups.extend(groups)
                time.sleep(5)  # Pause entre recherches
            
            # Dédupliquer
            all_groups = list(set(all_groups))
            logger.info(f"\n📊 Total groupes uniques trouvés: {len(all_groups)}")
            
            # Rejoindre les groupes (limite à 10 par session)
            for i, group_url in enumerate(all_groups[:10], 1):
                logger.info(f"\n[{i}/10] Traitement: {group_url}")
                self.join_group(page, group_url)
                time.sleep(10)  # Pause pour éviter spam
            
            # Sauvegarder liste groupes
            with open(BASE_DIR / 'data' / 'facebook_groups.json', 'w') as f:
                json.dump({
                    'discovered_groups': all_groups,
                    'joined_groups': self.groups_joined,
                    'discovered_at': datetime.now().isoformat()
                }, f, indent=2)
            
            logger.info("\n✅ Découverte terminée!")
            logger.info(f"📁 Liste sauvegardée dans data/facebook_groups.json")
            
            browser.close()
    
    def run_monitoring(self):
        """Mode monitoring : surveiller et engager sur les groupes"""
        logger.info("=" * 60)
        logger.info("👀 MODE MONITORING - Engagement automatique")
        logger.info("=" * 60)
        
        # Charger liste de groupes
        groups_file = BASE_DIR / 'data' / 'facebook_groups.json'
        
        if not groups_file.exists():
            logger.error("❌ Aucun groupe trouvé. Lancez d'abord run_discovery()")
            return
        
        with open(groups_file, 'r') as f:
            data = json.load(f)
            joined_groups = [g['url'] for g in data.get('joined_groups', [])]
        
        if not joined_groups:
            logger.warning("⚠️ Aucun groupe rejoint")
            return
        
        logger.info(f"📊 Monitoring de {len(joined_groups)} groupes...")
        
        if not self.email or not self.password:
            logger.error("❌ FACEBOOK_EMAIL et FACEBOOK_PASSWORD requis")
            return
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = context.new_page()
            
            # Connexion
            if not self.login(page):
                browser.close()
                return
            
            # Monitoring de chaque groupe
            for group_url in joined_groups[:5]:  # Limite à 5 groupes par run
                logger.info(f"\n{'='*50}")
                logger.info(f"Groupe: {group_url}")
                
                posts = self.monitor_group_posts(page, group_url)
                
                # Commenter les posts qualifiés
                for post in posts:
                    if post['score'] >= 60:  # Seuil pour commenter
                        self.comment_on_post(page, post)
                        self.posts_found.append(post)
                        time.sleep(15)  # Pause entre commentaires
                
                time.sleep(10)  # Pause entre groupes
            
            browser.close()
        
        # Sauvegarde et alertes
        if self.posts_found:
            self.save_to_sheets()
            self.send_telegram_alert(self.posts_found)
        
        logger.info("\n✅ Monitoring terminé!")
        logger.info(f"📊 {len(self.posts_found)} posts traités")


if __name__ == "__main__":
    bot = FacebookGroupsBot()
    
    import sys
    
    if len(sys.argv) > 1:
        mode = sys.argv[1]
        
        if mode == 'discovery':
            bot.run_discovery()
        elif mode == 'monitoring':
            bot.run_monitoring()
        else:
            print("Usage: python facebook_bot.py [discovery|monitoring]")
    else:
        # Par défaut: monitoring
        bot.run_monitoring()
