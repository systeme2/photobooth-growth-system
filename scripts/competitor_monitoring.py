#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Competitor Monitoring
Surveillance des concurrents sur Google My Business
"""

import os
import re
import time
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

# Imports
try:
    from playwright.sync_api import sync_playwright
    from dotenv import load_dotenv
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
    import requests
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
        logging.FileHandler(BASE_DIR / 'logs' / 'competitor_monitoring.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class CompetitorMonitor:
    """Monitoring des concurrents GMB"""
    
    def __init__(self):
        self.business_name = os.getenv('BUSINESS_NAME', 'Photobooth-92')
        
        # Concurrents à surveiller (URLs GMB)
        self.competitors = self.load_competitors()
        
        # Données collectées
        self.competitor_data = []
        
        logger.info("👁️ CompetitorMonitor initialisé")
    
    def load_competitors(self) -> List[Dict]:
        """Charger la liste des concurrents"""
        
        competitors_file = BASE_DIR / 'config' / 'competitors.json'
        
        if competitors_file.exists():
            with open(competitors_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # Liste par défaut (à personnaliser)
        default_competitors = [
            {
                'name': 'Concurrent 1',
                'gmb_url': '',  # URL Google Maps
                'website': '',
                'active': True
            }
        ]
        
        # Créer le fichier
        competitors_file.parent.mkdir(parents=True, exist_ok=True)
        with open(competitors_file, 'w', encoding='utf-8') as f:
            json.dump(default_competitors, f, indent=2)
        
        logger.info(f"📝 Fichier competitors.json créé dans config/")
        
        return default_competitors
    
    def search_competitors_by_keyword(self, keyword: str, location: str) -> List[Dict]:
        """Rechercher des concurrents via Google Maps"""
        
        logger.info(f"🔍 Recherche concurrents: '{keyword}' à {location}")
        
        competitors = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # Recherche Google Maps
                search_query = f"{keyword} {location}"
                url = f"https://www.google.com/maps/search/{search_query.replace(' ', '+')}"
                
                page.goto(url, timeout=30000)
                time.sleep(5)
                
                # Scroll pour charger résultats
                for _ in range(3):
                    page.evaluate("window.scrollBy(0, 500)")
                    time.sleep(2)
                
                # Extraire les résultats
                results = page.query_selector_all('div[role="article"]')
                
                logger.info(f"  📊 {len(results)} résultats trouvés")
                
                for result in results[:20]:  # Top 20
                    try:
                        # Nom
                        name_elem = result.query_selector('div.fontHeadlineSmall')
                        name = name_elem.inner_text() if name_elem else ""
                        
                        # Note
                        rating_elem = result.query_selector('span[role="img"]')
                        rating_text = rating_elem.get_attribute('aria-label') if rating_elem else ""
                        rating_match = re.search(r'([\d,]+)', rating_text)
                        rating = float(rating_match.group(1).replace(',', '.')) if rating_match else 0
                        
                        # Nombre d'avis
                        reviews_elem = result.query_selector('span.fontBodyMedium')
                        reviews_text = reviews_elem.inner_text() if reviews_elem else ""
                        reviews_match = re.search(r'(\d+)', reviews_text)
                        nb_reviews = int(reviews_match.group(1)) if reviews_match else 0
                        
                        # Lien GMB
                        link_elem = result.query_selector('a[href*="maps"]')
                        gmb_url = link_elem.get_attribute('href') if link_elem else ""
                        
                        if name and name != self.business_name:
                            competitor = {
                                'name': name,
                                'rating': rating,
                                'nb_reviews': nb_reviews,
                                'gmb_url': gmb_url,
                                'search_position': len(competitors) + 1,
                                'discovered_at': datetime.now().isoformat()
                            }
                            
                            competitors.append(competitor)
                            
                            logger.info(f"  ✓ {name} - {rating}⭐ ({nb_reviews} avis)")
                    
                    except Exception as e:
                        logger.debug(f"  ⚠️ Erreur extraction: {e}")
                        continue
                
                browser.close()
        
        except Exception as e:
            logger.error(f"❌ Erreur recherche: {e}")
        
        logger.info(f"✅ {len(competitors)} concurrents trouvés")
        return competitors
    
    def scrape_competitor_details(self, competitor: Dict) -> Dict:
        """Scraper les détails d'un concurrent"""
        
        logger.info(f"🔍 Scraping: {competitor['name']}")
        
        if not competitor.get('gmb_url'):
            logger.warning("  ⚠️ Pas d'URL GMB")
            return competitor
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                page.goto(competitor['gmb_url'], timeout=30000)
                time.sleep(3)
                
                # Note
                try:
                    rating_elem = page.query_selector('div.F7nice span[aria-label*="étoiles"]')
                    if rating_elem:
                        rating_text = rating_elem.get_attribute('aria-label')
                        rating_match = re.search(r'([\d,]+)', rating_text)
                        competitor['rating'] = float(rating_match.group(1).replace(',', '.')) if rating_match else 0
                except:
                    pass
                
                # Nombre d'avis
                try:
                    reviews_elem = page.query_selector('div.F7nice span[aria-label*="avis"]')
                    if reviews_elem:
                        reviews_text = reviews_elem.get_attribute('aria-label')
                        reviews_match = re.search(r'(\d+)', reviews_text)
                        competitor['nb_reviews'] = int(reviews_match.group(1)) if reviews_match else 0
                except:
                    pass
                
                # Adresse
                try:
                    address_btn = page.query_selector('button[data-item-id*="address"]')
                    if address_btn:
                        competitor['address'] = address_btn.get_attribute('aria-label')
                except:
                    pass
                
                # Téléphone
                try:
                    phone_btn = page.query_selector('button[data-item-id*="phone"]')
                    if phone_btn:
                        phone_text = phone_btn.get_attribute('aria-label')
                        phone_match = re.search(r'0[\d\s]+', phone_text)
                        competitor['phone'] = phone_match.group(0) if phone_match else ""
                except:
                    pass
                
                # Website
                try:
                    website_btn = page.query_selector('a[data-item-id*="authority"]')
                    if website_btn:
                        competitor['website'] = website_btn.get_attribute('href')
                except:
                    pass
                
                # Horaires
                try:
                    hours_btn = page.query_selector('button[aria-label*="Horaires"]')
                    if hours_btn:
                        hours_btn.click()
                        time.sleep(1)
                        
                        hours_table = page.query_selector('table[aria-label*="Horaires"]')
                        if hours_table:
                            hours_text = hours_table.inner_text()
                            competitor['hours'] = hours_text
                except:
                    pass
                
                # Photos
                try:
                    photos = page.query_selector_all('button[aria-label*="Photo"]')
                    competitor['nb_photos'] = len(photos)
                except:
                    pass
                
                # Derniers avis
                try:
                    # Cliquer sur onglet avis
                    reviews_tab = page.query_selector('button[aria-label*="Avis"]')
                    if reviews_tab:
                        reviews_tab.click()
                        time.sleep(2)
                        
                        # Scraper les 5 derniers avis
                        review_elements = page.query_selector_all('div.jftiEf')[:5]
                        
                        recent_reviews = []
                        
                        for review_elem in review_elements:
                            try:
                                # Note
                                stars_elem = review_elem.query_selector('span[role="img"]')
                                stars_text = stars_elem.get_attribute('aria-label') if stars_elem else ""
                                stars_match = re.search(r'(\d+)', stars_text)
                                stars = int(stars_match.group(1)) if stars_match else 0
                                
                                # Texte
                                text_elem = review_elem.query_selector('span.wiI7pd')
                                text = text_elem.inner_text() if text_elem else ""
                                
                                # Date
                                date_elem = review_elem.query_selector('span.rsqaWe')
                                date = date_elem.inner_text() if date_elem else ""
                                
                                recent_reviews.append({
                                    'stars': stars,
                                    'text': text[:200],
                                    'date': date
                                })
                            
                            except:
                                continue
                        
                        competitor['recent_reviews'] = recent_reviews
                
                except Exception as e:
                    logger.debug(f"  ⚠️ Erreur avis: {e}")
                
                browser.close()
                
                logger.info(f"  ✅ {competitor['rating']}⭐ - {competitor['nb_reviews']} avis")
        
        except Exception as e:
            logger.error(f"  ❌ Erreur scraping: {e}")
        
        competitor['scraped_at'] = datetime.now().isoformat()
        
        return competitor
    
    def analyze_competitor_strengths_weaknesses(self, competitor: Dict) -> Dict:
        """Analyser forces et faiblesses d'un concurrent"""
        
        strengths = []
        weaknesses = []
        
        # Note
        if competitor.get('rating', 0) >= 4.5:
            strengths.append(f"Excellente note ({competitor['rating']}⭐)")
        elif competitor.get('rating', 0) < 4.0:
            weaknesses.append(f"Note moyenne ({competitor['rating']}⭐)")
        
        # Nombre d'avis
        if competitor.get('nb_reviews', 0) >= 100:
            strengths.append(f"Nombreux avis ({competitor['nb_reviews']})")
        elif competitor.get('nb_reviews', 0) < 20:
            weaknesses.append(f"Peu d'avis ({competitor['nb_reviews']})")
        
        # Photos
        if competitor.get('nb_photos', 0) >= 50:
            strengths.append(f"Beaucoup de photos ({competitor['nb_photos']})")
        elif competitor.get('nb_photos', 0) < 10:
            weaknesses.append("Peu de photos")
        
        # Website
        if not competitor.get('website'):
            weaknesses.append("Pas de site web")
        
        # Avis récents
        recent_reviews = competitor.get('recent_reviews', [])
        if recent_reviews:
            avg_recent = sum(r['stars'] for r in recent_reviews) / len(recent_reviews)
            if avg_recent >= 4.5:
                strengths.append("Avis récents très positifs")
            elif avg_recent < 3.5:
                weaknesses.append("Avis récents mitigés")
        
        competitor['strengths'] = strengths
        competitor['weaknesses'] = weaknesses
        competitor['analysis_done'] = True
        
        return competitor
    
    def save_to_sheets(self):
        """Sauvegarder dans Google Sheets"""
        
        if not self.competitor_data:
            return
        
        logger.info(f"💾 Sauvegarde de {len(self.competitor_data)} concurrents...")
        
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
                
                # Sheet Concurrence
                try:
                    sheet = spreadsheet.worksheet('👁️ Concurrence')
                except:
                    sheet = spreadsheet.add_worksheet('👁️ Concurrence', rows=100, cols=12)
                    headers = [
                        'Date Scraping', 'Nom', 'Note', 'Nb Avis', 'Position',
                        'Website', 'Téléphone', 'Nb Photos',
                        'Points Forts', 'Points Faibles', 'URL GMB', 'Notes'
                    ]
                    sheet.append_row(headers)
                
                # Ajouter les concurrents
                for comp in self.competitor_data:
                    row = [
                        comp.get('scraped_at', ''),
                        comp.get('name', ''),
                        comp.get('rating', 0),
                        comp.get('nb_reviews', 0),
                        comp.get('search_position', ''),
                        comp.get('website', ''),
                        comp.get('phone', ''),
                        comp.get('nb_photos', 0),
                        ', '.join(comp.get('strengths', [])),
                        ', '.join(comp.get('weaknesses', [])),
                        comp.get('gmb_url', ''),
                        ''
                    ]
                    sheet.append_row(row)
                
                logger.info("✅ Données sauvegardées dans Google Sheets")
                
            except Exception as e:
                logger.error(f"❌ Erreur ouverture sheet: {e}")
        
        except Exception as e:
            logger.error(f"❌ Erreur Google Sheets: {e}")
    
    def send_telegram_alert(self):
        """Alerte Telegram avec résumé"""
        
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        chat_id = os.getenv('TELEGRAM_CHAT_ID')
        
        if not bot_token or not chat_id or not self.competitor_data:
            return
        
        logger.info("📱 Envoi alerte Telegram...")
        
        # Stats
        avg_rating = sum(c.get('rating', 0) for c in self.competitor_data) / len(self.competitor_data)
        avg_reviews = sum(c.get('nb_reviews', 0) for c in self.competitor_data) / len(self.competitor_data)
        
        message = f"👁️ *MONITORING CONCURRENCE*\n\n"
        message += f"📊 {len(self.competitor_data)} concurrents analysés\n\n"
        message += f"Moyenne marché :\n"
        message += f"• Note : {avg_rating:.1f}⭐\n"
        message += f"• Avis : {avg_reviews:.0f}\n\n"
        
        # Top 3
        sorted_comps = sorted(
            self.competitor_data,
            key=lambda x: (x.get('rating', 0) * 0.6 + min(x.get('nb_reviews', 0) / 100, 1) * 0.4),
            reverse=True
        )
        
        message += "🏆 *TOP 3 :*\n"
        for i, comp in enumerate(sorted_comps[:3], 1):
            message += f"{i}. {comp['name']}\n"
            message += f"   {comp.get('rating', 0)}⭐ ({comp.get('nb_reviews', 0)} avis)\n"
        
        message += f"\n📊 Dashboard mis à jour !"
        
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        data = {
            'chat_id': chat_id,
            'text': message,
            'parse_mode': 'Markdown'
        }
        
        try:
            response = requests.post(url, data=data, timeout=10)
            if response.status_code == 200:
                logger.info("✅ Alerte Telegram envoyée")
        except Exception as e:
            logger.error(f"❌ Erreur Telegram: {e}")
    
    def run_discovery(self):
        """Mode découverte : rechercher les concurrents"""
        
        logger.info("=" * 60)
        logger.info("🔍 DISCOVERY - Recherche concurrents")
        logger.info("=" * 60)
        
        keywords = [
            'photobooth',
            'location photobooth',
            'photobooth mariage'
        ]
        
        location = 'Hauts-de-Seine'
        
        all_competitors = []
        
        for keyword in keywords:
            competitors = self.search_competitors_by_keyword(keyword, location)
            all_competitors.extend(competitors)
            time.sleep(5)
        
        # Dédupliquer par nom
        seen = set()
        unique_competitors = []
        
        for comp in all_competitors:
            if comp['name'] not in seen:
                seen.add(comp['name'])
                unique_competitors.append(comp)
        
        logger.info(f"\n📊 Total concurrents uniques: {len(unique_competitors)}")
        
        # Sauvegarder
        competitors_file = BASE_DIR / 'config' / 'competitors.json'
        
        with open(competitors_file, 'w', encoding='utf-8') as f:
            json.dump(unique_competitors, f, ensure_ascii=False, indent=2)
        
        logger.info(f"✅ Liste sauvegardée dans config/competitors.json")
    
    def run_monitoring(self):
        """Mode monitoring : surveiller les concurrents"""
        
        logger.info("=" * 60)
        logger.info("👁️ MONITORING - Analyse concurrents")
        logger.info("=" * 60)
        
        # Charger concurrents
        if not self.competitors or not self.competitors[0].get('gmb_url'):
            logger.warning("⚠️ Aucun concurrent configuré")
            logger.info("💡 Lancez d'abord run_discovery() pour trouver des concurrents")
            return
        
        # Analyser chaque concurrent
        for i, competitor in enumerate(self.competitors[:10], 1):
            logger.info(f"\n[{i}/{min(10, len(self.competitors))}] {competitor['name']}")
            
            # Scraper détails
            competitor = self.scrape_competitor_details(competitor)
            
            # Analyser
            competitor = self.analyze_competitor_strengths_weaknesses(competitor)
            
            self.competitor_data.append(competitor)
            
            time.sleep(5)  # Pause entre requêtes
        
        # Sauvegarde
        self.save_to_sheets()
        self.send_telegram_alert()
        
        # Sauvegarde JSON
        with open(BASE_DIR / 'data' / 'competitors_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(self.competitor_data, f, ensure_ascii=False, indent=2)
        
        logger.info("\n✅ Monitoring terminé!")


if __name__ == "__main__":
    monitor = CompetitorMonitor()
    
    import sys
    
    if len(sys.argv) > 1:
        mode = sys.argv[1]
        
        if mode == 'discovery':
            monitor.run_discovery()
        elif mode == 'monitoring':
            monitor.run_monitoring()
        else:
            print("Usage: python competitor_monitoring.py [discovery|monitoring]")
    else:
        # Par défaut: monitoring
        monitor.run_monitoring()
