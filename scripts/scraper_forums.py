#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Radar Leads Photobooth - Forum Scraper
Scrape forums mariages pour détecter les opportunités
"""

import os
import re
import time
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

# Imports externes
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    import pandas as pd
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
    import requests
    from dotenv import load_dotenv
except ImportError as e:
    print(f"❌ Erreur import: {e}")
    print("Installez les dépendances: pip install -r requirements.txt")
    exit(1)

# Configuration
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(BASE_DIR / 'logs' / 'scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ForumScraper:
    """Scraper de forums mariages pour détecter les leads"""
    
    def __init__(self):
        self.leads: List[Dict] = []
        
        # Configuration depuis .env
        self.telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.min_score = int(os.getenv('MIN_LEAD_SCORE', 60))
        self.hot_score = int(os.getenv('HOT_LEAD_SCORE', 120))
        self.sheet_name = os.getenv('GOOGLE_SHEET_NAME', 'Photobooth_Leads')
        
        # Keywords pour la recherche
        self.keywords = [
            'photobooth', 'photo booth', 'borne photo', 'borne à photos',
            'animation mariage', 'animation anniversaire', 'animation soirée',
            'cherche photobooth', 'besoin photobooth', 'location photobooth',
            'recommandation photobooth', 'conseil photobooth'
        ]
        
        # Localisations cibles
        locations_str = os.getenv('TARGET_LOCATIONS', '')
        self.locations = [loc.strip() for loc in locations_str.split(',') if loc.strip()]
        
        logger.info("🚀 ForumScraper initialisé")
    
    def calculate_score(self, post: Dict) -> int:
        """Calcul du score de qualification du lead"""
        score = 0
        text = post.get('content', '').lower()
        title = post.get('title', '').lower()
        full_text = f"{title} {text}"
        
        # Date événement mentionnée (+50)
        date_patterns = [
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',
            r'(janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|septembre|octobre|novembre|décembre|decembre)\s+\d{4}',
            r'dans\s+\d+\s+(jours?|semaines?|mois)',
            r'le\s+\d{1,2}\s+(janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|septembre|octobre|novembre|décembre|decembre)',
            r'(en|le)\s+(janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|septembre|octobre|novembre|décembre|decembre)',
            r'(printemps|été|ete|automne|hiver)\s+\d{4}',
            r'\d{4}',
            r'prochain',
            r'prochaine'
        ]
        
        for pattern in date_patterns:
            if re.search(pattern, full_text):
                score += 50
                post['has_date'] = True
                logger.debug(f"  ✓ Date trouvée: +50 points")
                break
        
        # Budget mentionné (+40)
        budget_patterns = [
            r'\d+\s*€',
            r'\d+\s*euros?',
            r'budget\s*:?\s*\d+',
            r'prix\s*:?\s*\d+',
            r'environ\s+\d+',
            r'autour\s+de\s+\d+'
        ]
        
        for pattern in budget_patterns:
            if re.search(pattern, full_text):
                score += 40
                post['has_budget'] = True
                logger.debug(f"  ✓ Budget trouvé: +40 points")
                break
        
        # Localisation IDF/92 (+60)
        for loc in self.locations:
            if loc.lower() in full_text:
                score += 60
                post['location'] = loc
                logger.debug(f"  ✓ Localisation trouvée ({loc}): +60 points")
                break
        
        # Intention d'achat (+30)
        intent_words = [
            'cherche', 'recherche', 'besoin', 'besoins',
            'recommandation', 'recommandations', 'conseil', 'conseils',
            'qui connait', 'qui connaît', 'des idées', 'des idees',
            'quelqu\'un', 'quelquun', 'vous connaissez',
            'je veux', 'je voudrais', 'j\'aimerais', 'jaimerais',
            'je souhaite', 'nous cherchons', 'nous recherchons',
            'help', 'aide', 'aider'
        ]
        
        for word in intent_words:
            if word in full_text:
                score += 30
                post['has_intent'] = True
                logger.debug(f"  ✓ Intent trouvé ({word}): +30 points")
                break
        
        # Urgence (+20)
        urgency_words = [
            'urgent', 'urgence', 'rapidement', 'vite',
            'bientôt', 'bientot', 'dans peu de temps',
            'au plus vite', 'des que possible', 'dès que possible',
            'immédiatement', 'immediatement', 'tout de suite',
            'cette semaine', 'ce mois', 'ce week-end'
        ]
        
        for word in urgency_words:
            if word in full_text:
                score += 20
                post['is_urgent'] = True
                logger.debug(f"  ✓ Urgence détectée: +20 points")
                break
        
        # Contact fourni (+25)
        contact_patterns = [
            r'[\w\.-]+@[\w\.-]+\.\w+',  # Email
            r'0[1-9][\s\.\-]?\d{2}[\s\.\-]?\d{2}[\s\.\-]?\d{2}[\s\.\-]?\d{2}',  # Téléphone FR
            r'\+33[\s\.\-]?\d[\s\.\-]?\d{2}[\s\.\-]?\d{2}[\s\.\-]?\d{2}[\s\.\-]?\d{2}'
        ]
        
        for pattern in contact_patterns:
            if re.search(pattern, full_text):
                score += 25
                post['has_contact'] = True
                logger.debug(f"  ✓ Contact trouvé: +25 points")
                break
        
        return score
    
    def scrape_mariages_net(self) -> List[Dict]:
        """Scraping Mariages.net"""
        logger.info("🔍 Scraping Mariages.net...")
        leads = []
        
        urls = [
            'https://www.mariages.net/forum/animation--f9523',
            'https://www.mariages.net/forum/organisation-du-mariage--f6242'
        ]
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                page = context.new_page()
                
                for url in urls:
                    try:
                        logger.info(f"  📄 Chargement: {url}")
                        page.goto(url, timeout=30000, wait_until='domcontentloaded')
                        time.sleep(2)
                        
                        # Attendre les topics
                        page.wait_for_selector('.topic-item, .forum-topic, [class*="topic"]', 
                                              timeout=10000)
                        
                        # Sélecteurs multiples
                        selectors = [
                            '.topic-item',
                            '.forum-topic',
                            '[class*="topic-row"]',
                            'tr[data-topic-id]'
                        ]
                        
                        topics = []
                        for selector in selectors:
                            topics = page.query_selector_all(selector)
                            if topics:
                                logger.info(f"  ✓ {len(topics)} topics trouvés avec {selector}")
                                break
                        
                        for idx, topic in enumerate(topics[:15], 1):
                            try:
                                # Extraction titre
                                title_elem = topic.query_selector(
                                    '.topic-title, .title, [class*="title"], a'
                                )
                                if not title_elem:
                                    continue
                                
                                title = title_elem.inner_text().strip()
                                
                                # Vérifier keywords
                                if not any(kw in title.lower() for kw in self.keywords):
                                    continue
                                
                                logger.info(f"  🎯 [{idx}] Keyword trouvé: {title[:60]}...")
                                
                                # Récupérer le lien
                                link_elem = topic.query_selector('a')
                                if not link_elem:
                                    continue
                                
                                link = link_elem.get_attribute('href')
                                if not link.startswith('http'):
                                    link = f"https://www.mariages.net{link}"
                                
                                # Visiter la page du topic
                                logger.info(f"    → Ouverture du topic...")
                                page.goto(link, timeout=30000, wait_until='domcontentloaded')
                                time.sleep(1)
                                
                                # Extraction contenu
                                content_selectors = [
                                    '.message-content',
                                    '.post-content',
                                    '[class*="message-body"]',
                                    '[class*="post-body"]'
                                ]
                                
                                content = ""
                                for selector in content_selectors:
                                    content_elem = page.query_selector(selector)
                                    if content_elem:
                                        content = content_elem.inner_text().strip()
                                        break
                                
                                # Extraction auteur
                                author_selectors = [
                                    '.author-name',
                                    '.username',
                                    '[class*="author"]',
                                    '[class*="username"]'
                                ]
                                
                                author = "Anonyme"
                                for selector in author_selectors:
                                    author_elem = page.query_selector(selector)
                                    if author_elem:
                                        author = author_elem.inner_text().strip()
                                        break
                                
                                # Extraction date
                                date_selectors = [
                                    '.post-date',
                                    '.date',
                                    '[class*="date"]',
                                    'time'
                                ]
                                
                                date_posted = datetime.now().strftime('%Y-%m-%d')
                                for selector in date_selectors:
                                    date_elem = page.query_selector(selector)
                                    if date_elem:
                                        date_posted = date_elem.inner_text().strip()
                                        break
                                
                                # Création du lead
                                lead = {
                                    'source': 'Mariages.net',
                                    'title': title,
                                    'content': content[:1000],
                                    'author': author,
                                    'date_posted': date_posted,
                                    'url': link,
                                    'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                                    'has_date': False,
                                    'has_budget': False,
                                    'location': '',
                                    'has_intent': False,
                                    'is_urgent': False,
                                    'has_contact': False,
                                    'score': 0
                                }
                                
                                # Calcul du score
                                lead['score'] = self.calculate_score(lead)
                                
                                if lead['score'] >= self.min_score:
                                    leads.append(lead)
                                    logger.info(f"    ✅ Lead qualifié (Score: {lead['score']})")
                                else:
                                    logger.info(f"    ⚠️ Score trop faible: {lead['score']}")
                                
                                # Retour à la liste
                                page.go_back(timeout=10000)
                                time.sleep(1)
                                
                            except Exception as e:
                                logger.error(f"    ❌ Erreur topic: {e}")
                                continue
                    
                    except Exception as e:
                        logger.error(f"  ❌ Erreur URL {url}: {e}")
                        continue
                
                browser.close()
        
        except Exception as e:
            logger.error(f"❌ Erreur Mariages.net: {e}")
        
        logger.info(f"✅ Mariages.net: {len(leads)} leads trouvés")
        return leads
    
    def scrape_aufeminin(self) -> List[Dict]:
        """Scraping Aufeminin.com"""
        logger.info("🔍 Scraping Aufeminin.com...")
        leads = []
        
        urls = [
            'https://mariage.aufeminin.com/forum/mariage-f2.html',
            'https://mariage.aufeminin.com/forum/organisation-f3.html'
        ]
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                page = context.new_page()
                
                for url in urls:
                    try:
                        logger.info(f"  📄 Chargement: {url}")
                        page.goto(url, timeout=30000, wait_until='domcontentloaded')
                        time.sleep(2)
                        
                        # Sélecteurs pour aufeminin
                        selectors = [
                            '.topic-row',
                            '[class*="topic"]',
                            'li[data-topic-id]'
                        ]
                        
                        topics = []
                        for selector in selectors:
                            topics = page.query_selector_all(selector)
                            if topics:
                                logger.info(f"  ✓ {len(topics)} topics trouvés")
                                break
                        
                        for idx, topic in enumerate(topics[:15], 1):
                            try:
                                # Extraction titre
                                title_elem = topic.query_selector('.topic-title, a')
                                if not title_elem:
                                    continue
                                
                                title = title_elem.inner_text().strip()
                                
                                # Vérifier keywords
                                if not any(kw in title.lower() for kw in self.keywords):
                                    continue
                                
                                logger.info(f"  🎯 [{idx}] Keyword trouvé: {title[:60]}...")
                                
                                # Récupérer le lien
                                link = title_elem.get_attribute('href')
                                if not link:
                                    link_elem = topic.query_selector('a')
                                    if link_elem:
                                        link = link_elem.get_attribute('href')
                                
                                if not link:
                                    continue
                                
                                if not link.startswith('http'):
                                    link = f"https://mariage.aufeminin.com{link}"
                                
                                # Visiter le topic
                                logger.info(f"    → Ouverture du topic...")
                                page.goto(link, timeout=30000, wait_until='domcontentloaded')
                                time.sleep(1)
                                
                                # Extraction contenu
                                content_elem = page.query_selector(
                                    '.post-content, .message-content, [class*="post-body"]'
                                )
                                content = content_elem.inner_text().strip() if content_elem else ""
                                
                                # Auteur
                                author_elem = page.query_selector('.username, [class*="author"]')
                                author = author_elem.inner_text().strip() if author_elem else "Anonyme"
                                
                                # Lead
                                lead = {
                                    'source': 'Aufeminin',
                                    'title': title,
                                    'content': content[:1000],
                                    'author': author,
                                    'date_posted': datetime.now().strftime('%Y-%m-%d'),
                                    'url': link,
                                    'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                                    'has_date': False,
                                    'has_budget': False,
                                    'location': '',
                                    'has_intent': False,
                                    'is_urgent': False,
                                    'has_contact': False,
                                    'score': 0
                                }
                                
                                lead['score'] = self.calculate_score(lead)
                                
                                if lead['score'] >= self.min_score:
                                    leads.append(lead)
                                    logger.info(f"    ✅ Lead qualifié (Score: {lead['score']})")
                                else:
                                    logger.info(f"    ⚠️ Score trop faible: {lead['score']}")
                                
                                page.go_back(timeout=10000)
                                time.sleep(1)
                                
                            except Exception as e:
                                logger.error(f"    ❌ Erreur topic: {e}")
                                continue
                    
                    except Exception as e:
                        logger.error(f"  ❌ Erreur URL {url}: {e}")
                        continue
                
                browser.close()
        
        except Exception as e:
            logger.error(f"❌ Erreur Aufeminin: {e}")
        
        logger.info(f"✅ Aufeminin: {len(leads)} leads trouvés")
        return leads
    
    def save_to_sheets(self):
        """Enregistrement dans Google Sheets"""
        if not self.leads:
            logger.warning("❌ Aucun lead à sauvegarder")
            return False
        
        logger.info(f"💾 Sauvegarde de {len(self.leads)} leads dans Google Sheets...")
        
        try:
            creds_path = BASE_DIR / 'credentials' / 'google_credentials.json'
            
            if not creds_path.exists():
                logger.error(f"❌ Fichier credentials introuvable: {creds_path}")
                return False
            
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            creds = ServiceAccountCredentials.from_json_keyfile_name(str(creds_path), scope)
            client = gspread.authorize(creds)
            
            # Ouvrir ou créer la feuille
            try:
                sheet = client.open(self.sheet_name).sheet1
                logger.info(f"  ✓ Sheet existante ouverte: {self.sheet_name}")
            except:
                logger.info(f"  📝 Création d'une nouvelle sheet: {self.sheet_name}")
                spreadsheet = client.create(self.sheet_name)
                # Partager avec ton email
                email = os.getenv('GOOGLE_USER_EMAIL', 'ton-email@gmail.com')
                spreadsheet.share(email, perm_type='user', role='writer')
                sheet = spreadsheet.sheet1
                
                # Headers
                headers = [
                    'Date Scraping', 'Source', 'Score', 'Titre', 'Contenu',
                    'Auteur', 'Date Post', 'URL', 'A Date', 'A Budget',
                    'Localisation', 'A Intent', 'Urgent', 'A Contact',
                    'Statut', 'Date Contact', 'Notes'
                ]
                sheet.append_row(headers)
                logger.info("  ✓ Headers ajoutés")
            
            # Ajout des leads
            for lead in self.leads:
                row = [
                    lead['scraped_at'],
                    lead['source'],
                    lead['score'],
                    lead['title'],
                    lead['content'][:500],
                    lead['author'],
                    lead['date_posted'],
                    lead['url'],
                    'Oui' if lead['has_date'] else 'Non',
                    'Oui' if lead['has_budget'] else 'Non',
                    lead['location'],
                    'Oui' if lead['has_intent'] else 'Non',
                    'Oui' if lead['is_urgent'] else 'Non',
                    'Oui' if lead['has_contact'] else 'Non',
                    'Nouveau',
                    '',
                    ''
                ]
                sheet.append_row(row)
            
            logger.info(f"✅ {len(self.leads)} leads sauvegardés!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur Google Sheets: {e}")
            return False
    
    def send_telegram_alert(self, hot_leads: List[Dict]):
        """Envoi alerte Telegram pour leads chauds"""
        if not hot_leads:
            return
        
        if not self.telegram_token or not self.telegram_chat_id:
            logger.warning("⚠️ Telegram non configuré")
            return
        
        logger.info(f"📱 Envoi alerte Telegram pour {len(hot_leads)} leads chauds...")
        
        message = f"🔥 *{len(hot_leads)} LEAD(S) CHAUD(S) DÉTECTÉ(S)!*\n\n"
        
        for lead in hot_leads[:5]:
            message += f"📊 Score: *{lead['score']}*\n"
            message += f"📝 {lead['title'][:80]}\n"
            message += f"🌐 Source: {lead['source']}\n"
            message += f"🔗 {lead['url']}\n"
            
            # Indicateurs
            indicators = []
            if lead['has_date']:
                indicators.append('📅 Date')
            if lead['has_budget']:
                indicators.append('💰 Budget')
            if lead['location']:
                indicators.append(f'📍 {lead["location"]}')
            if lead['is_urgent']:
                indicators.append('⚡ Urgent')
            
            if indicators:
                message += f"ℹ️ {' • '.join(indicators)}\n"
            
            message += f"{'─' * 30}\n\n"
        
        url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
        data = {
            'chat_id': self.telegram_chat_id,
            'text': message,
            'parse_mode': 'Markdown',
            'disable_web_page_preview': True
        }
        
        try:
            response = requests.post(url, data=data, timeout=10)
            if response.status_code == 200:
                logger.info(f"✅ Alerte Telegram envoyée!")
            else:
                logger.error(f"❌ Erreur Telegram: {response.status_code}")
        except Exception as e:
            logger.error(f"❌ Erreur Telegram: {e}")
    
    def run(self):
        """Exécution complète du scraping"""
        logger.info("=" * 60)
        logger.info("🚀 DÉMARRAGE DU RADAR PHOTOBOOTH")
        logger.info(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 60)
        
        # Scraping
        leads_mariages = self.scrape_mariages_net()
        leads_aufeminin = self.scrape_aufeminin()
        
        # Consolidation
        self.leads = leads_mariages + leads_aufeminin
        
        # Tri par score
        self.leads.sort(key=lambda x: x['score'], reverse=True)
        
        # Stats
        total = len(self.leads)
        hot_leads = [l for l in self.leads if l['score'] >= self.hot_score]
        avg_score = sum(l['score'] for l in self.leads) / total if total > 0 else 0
        
        logger.info("")
        logger.info("=" * 60)
        logger.info("📊 RÉSULTATS")
        logger.info("=" * 60)
        logger.info(f"  Total leads: {total}")
        logger.info(f"  Leads chauds (≥{self.hot_score}): {len(hot_leads)}")
        logger.info(f"  Score moyen: {avg_score:.1f}")
        
        if hot_leads:
            logger.info("")
            logger.info("🔥 TOP 3 LEADS:")
            for i, lead in enumerate(hot_leads[:3], 1):
                logger.info(f"  {i}. [{lead['score']}pts] {lead['title'][:60]}")
        
        logger.info("=" * 60)
        
        # Sauvegarde
        if self.leads:
            self.save_to_sheets()
            self.send_telegram_alert(hot_leads)
        
        logger.info("✅ Scraping terminé!")
        logger.info("")
        
        return {
            'total_leads': total,
            'hot_leads': len(hot_leads),
            'avg_score': avg_score,
            'timestamp': datetime.now().isoformat()
        }


if __name__ == "__main__":
    scraper = ForumScraper()
    results = scraper.run()
    
    # Sauvegarde résultats
    results_path = BASE_DIR / 'data' / f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(results_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
