#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
B2B Outreach Automation
Scraping + Cold Emails automatisés pour partenariats B2B
"""

import os
import re
import time
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional

# Imports
try:
    from playwright.sync_api import sync_playwright
    import requests
    from dotenv import load_dotenv
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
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
        logging.FileHandler(BASE_DIR / 'logs' / 'b2b_outreach.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class B2BProspector:
    """Prospection B2B automatisée"""
    
    def __init__(self):
        self.business_name = os.getenv('BUSINESS_NAME', 'Photobooth-92')
        self.website = os.getenv('BUSINESS_WEBSITE', 'https://photobooth-92.fr')
        self.email_from = os.getenv('BUSINESS_EMAIL')
        self.phone = os.getenv('BUSINESS_PHONE')
        
        # Configuration SMTP
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_user = os.getenv('SMTP_USER')
        self.smtp_password = os.getenv('SMTP_PASSWORD')
        
        # Prospects
        self.prospects = []
        
        logger.info("🎯 B2BProspector initialisé")
    
    def scrape_wedding_planners(self) -> List[Dict]:
        """Scraper les wedding planners IDF"""
        logger.info("💍 Scraping wedding planners...")
        
        prospects = []
        
        search_queries = [
            'wedding planner hauts-de-seine',
            'wedding planner île-de-france',
            'organisateur mariage 92',
            'wedding planner paris'
        ]
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            for query in search_queries:
                try:
                    # Recherche Google
                    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
                    page.goto(url, timeout=30000)
                    time.sleep(2)
                    
                    # Extraire résultats
                    results = page.query_selector_all('div.g')
                    
                    for result in results[:10]:
                        try:
                            # Titre
                            title_elem = result.query_selector('h3')
                            title = title_elem.inner_text() if title_elem else ""
                            
                            # URL
                            link_elem = result.query_selector('a')
                            url = link_elem.get_attribute('href') if link_elem else ""
                            
                            # Description
                            desc_elem = result.query_selector('div.VwiC3b')
                            description = desc_elem.inner_text() if desc_elem else ""
                            
                            if title and url and 'http' in url:
                                prospect = {
                                    'type': 'Wedding Planner',
                                    'name': title,
                                    'website': url,
                                    'description': description[:200],
                                    'source': f'Google: {query}',
                                    'scraped_at': datetime.now().isoformat(),
                                    'email': None,
                                    'phone': None,
                                    'status': 'Nouveau'
                                }
                                
                                prospects.append(prospect)
                                logger.info(f"  ✓ {title}")
                        
                        except Exception as e:
                            continue
                    
                    time.sleep(3)  # Pause entre requêtes
                
                except Exception as e:
                    logger.error(f"  ❌ Erreur query '{query}': {e}")
            
            browser.close()
        
        logger.info(f"✅ {len(prospects)} wedding planners trouvés")
        return prospects
    
    def scrape_venues(self) -> List[Dict]:
        """Scraper les lieux de réception"""
        logger.info("🏰 Scraping lieux de réception...")
        
        prospects = []
        
        search_queries = [
            'salle mariage hauts-de-seine',
            'château mariage île-de-france',
            'lieu réception 92',
            'domaine mariage paris'
        ]
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            for query in search_queries:
                try:
                    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
                    page.goto(url, timeout=30000)
                    time.sleep(2)
                    
                    results = page.query_selector_all('div.g')
                    
                    for result in results[:10]:
                        try:
                            title_elem = result.query_selector('h3')
                            title = title_elem.inner_text() if title_elem else ""
                            
                            link_elem = result.query_selector('a')
                            url = link_elem.get_attribute('href') if link_elem else ""
                            
                            desc_elem = result.query_selector('div.VwiC3b')
                            description = desc_elem.inner_text() if desc_elem else ""
                            
                            if title and url and 'http' in url:
                                prospect = {
                                    'type': 'Lieu de Réception',
                                    'name': title,
                                    'website': url,
                                    'description': description[:200],
                                    'source': f'Google: {query}',
                                    'scraped_at': datetime.now().isoformat(),
                                    'email': None,
                                    'phone': None,
                                    'status': 'Nouveau'
                                }
                                
                                prospects.append(prospect)
                                logger.info(f"  ✓ {title}")
                        
                        except Exception as e:
                            continue
                    
                    time.sleep(3)
                
                except Exception as e:
                    logger.error(f"  ❌ Erreur query '{query}': {e}")
            
            browser.close()
        
        logger.info(f"✅ {len(prospects)} lieux trouvés")
        return prospects
    
    def scrape_event_agencies(self) -> List[Dict]:
        """Scraper les agences événementielles"""
        logger.info("🎊 Scraping agences événementielles...")
        
        prospects = []
        
        search_queries = [
            'agence événementielle île-de-france',
            'organisateur événements 92',
            'event agency paris'
        ]
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            for query in search_queries:
                try:
                    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
                    page.goto(url, timeout=30000)
                    time.sleep(2)
                    
                    results = page.query_selector_all('div.g')
                    
                    for result in results[:8]:
                        try:
                            title_elem = result.query_selector('h3')
                            title = title_elem.inner_text() if title_elem else ""
                            
                            link_elem = result.query_selector('a')
                            url = link_elem.get_attribute('href') if link_elem else ""
                            
                            if title and url and 'http' in url:
                                prospect = {
                                    'type': 'Agence Événementielle',
                                    'name': title,
                                    'website': url,
                                    'description': '',
                                    'source': f'Google: {query}',
                                    'scraped_at': datetime.now().isoformat(),
                                    'email': None,
                                    'phone': None,
                                    'status': 'Nouveau'
                                }
                                
                                prospects.append(prospect)
                                logger.info(f"  ✓ {title}")
                        
                        except Exception as e:
                            continue
                    
                    time.sleep(3)
                
                except Exception as e:
                    logger.error(f"  ❌ Erreur query '{query}': {e}")
            
            browser.close()
        
        logger.info(f"✅ {len(prospects)} agences trouvées")
        return prospects
    
    def enrich_prospect(self, prospect: Dict) -> Dict:
        """Enrichir un prospect (email, téléphone)"""
        logger.info(f"🔍 Enrichissement: {prospect['name']}")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # Visiter le site
                page.goto(prospect['website'], timeout=30000)
                time.sleep(2)
                
                # Chercher page contact
                contact_links = page.query_selector_all('a[href*="contact"]')
                
                if contact_links:
                    contact_links[0].click()
                    time.sleep(2)
                
                # Extraire le contenu de la page
                content = page.content().lower()
                
                # Chercher email
                email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
                emails = re.findall(email_pattern, content)
                
                # Filtrer emails communs à ignorer
                ignored_domains = ['example.com', 'sentry.io', 'google.com', 'facebook.com']
                emails = [e for e in emails if not any(d in e for d in ignored_domains)]
                
                if emails:
                    prospect['email'] = emails[0]
                    logger.info(f"  ✉️ Email trouvé: {emails[0]}")
                
                # Chercher téléphone
                phone_pattern = r'0[1-9](?:[\s\.-]?\d{2}){4}'
                phones = re.findall(phone_pattern, content)
                
                if phones:
                    prospect['phone'] = phones[0]
                    logger.info(f"  📞 Tel trouvé: {phones[0]}")
                
                browser.close()
        
        except Exception as e:
            logger.warning(f"  ⚠️ Erreur enrichissement: {e}")
        
        return prospect
    
    def generate_email(self, prospect: Dict, sequence_step: int = 1) -> Dict:
        """Générer un email personnalisé"""
        
        templates = {
            1: {  # Premier contact
                'wedding_planner': {
                    'subject': f"Partenariat {self.business_name} x {prospect['name']}",
                    'body': f"""Bonjour,

Je suis Omar, gérant de {self.business_name}.

Je propose des photobooths haut de gamme pour mariages en Île-de-France et je travaille déjà avec plusieurs wedding planners.

Je souhaiterais vous proposer une collaboration avec commission attractive (15% sur chaque mariage).

Nos atouts :
• Matériel professionnel premium
• Installation et animation incluses
• Accessoires variés et originaux
• Impressions illimitées
• Service client réactif

Seriez-vous disponible pour échanger autour d'un café ?

Cordialement,
Omar
{self.business_name}
{self.website}
{self.phone}"""
                },
                'venue': {
                    'subject': f"Partenariat prestataire recommandé - {prospect['name']}",
                    'body': f"""Bonjour,

Je suis Omar de {self.business_name}, spécialiste location photobooth en Île-de-France.

Nous aimerions figurer dans vos recommandations de prestataires pour vos clients.

En échange, nous pouvons vous proposer :
• Une commission sur chaque prestation
• Une prestation gratuite pour vos événements internes
• Priorité sur les dates pour vos clients

Nous travaillons déjà avec plusieurs lieux de réception prestigieux en IDF.

Intéressé(e) par un partenariat gagnant-gagnant ?

Cordialement,
Omar
{self.website}
{self.phone}"""
                },
                'agency': {
                    'subject': f"Prestataire photobooth - Partenariat {self.business_name}",
                    'body': f"""Bonjour,

Je suis Omar de {self.business_name}.

Nous proposons des photobooths professionnels pour événements d'entreprise en Île-de-France.

Nos services :
• Photobooths premium avec animations personnalisées
• Gestion totale : installation, animation, démontage
• Branding aux couleurs de vos clients
• Reporting et analytics post-événement

Nous cherchons à développer des partenariats avec des agences événementielles de qualité.

Pourrions-nous échanger sur nos possibilités de collaboration ?

Cordialement,
Omar
{self.website}
{self.phone}"""
                }
            },
            2: {  # Relance J+3
                'default': {
                    'subject': f"Re: Partenariat {self.business_name}",
                    'body': f"""Bonjour,

Je reviens vers vous suite à mon message de lundi dernier concernant une collaboration entre {prospect['name']} et {self.business_name}.

Je comprends que vous soyez très sollicité(e), mais je suis convaincu que notre partenariat pourrait être bénéfique pour nous deux.

Seriez-vous disponible pour un échange téléphonique de 10 minutes cette semaine ?

Au plaisir,
Omar
{self.phone}"""
                }
            },
            3: {  # Relance J+7
                'default': {
                    'subject': f"Dernière tentative - {self.business_name}",
                    'body': f"""Bonjour,

C'est mon dernier message concernant une éventuelle collaboration.

Si le timing n'est pas bon actuellement, pas de souci ! 

Je reste disponible si vous souhaitez en discuter dans le futur.

Belle continuation,
Omar
{self.website}"""
                }
            }
        }
        
        # Sélectionner template
        prospect_type = prospect['type'].lower().replace(' ', '_')
        
        if sequence_step == 1:
            if 'wedding' in prospect_type or 'planner' in prospect_type:
                template = templates[1]['wedding_planner']
            elif 'lieu' in prospect_type or 'venue' in prospect_type:
                template = templates[1]['venue']
            else:
                template = templates[1]['agency']
        else:
            template = templates[sequence_step]['default']
        
        return template
    
    def send_email(self, prospect: Dict, email_content: Dict) -> bool:
        """Envoyer un email"""
        
        if not prospect['email']:
            logger.warning(f"  ⚠️ Pas d'email pour {prospect['name']}")
            return False
        
        if not self.smtp_user or not self.smtp_password:
            logger.warning("  ⚠️ Configuration SMTP manquante")
            return False
        
        logger.info(f"📧 Envoi email à {prospect['name']} ({prospect['email']})")
        
        try:
            # Créer message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = email_content['subject']
            msg['From'] = f"{self.business_name} <{self.email_from}>"
            msg['To'] = prospect['email']
            
            # Corps texte
            text_part = MIMEText(email_content['body'], 'plain', 'utf-8')
            msg.attach(text_part)
            
            # Connexion SMTP
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            
            # Envoi
            server.send_message(msg)
            server.quit()
            
            logger.info(f"  ✅ Email envoyé!")
            
            # Mise à jour prospect
            prospect['status'] = 'Contacté'
            prospect['last_contact'] = datetime.now().isoformat()
            prospect['emails_sent'] = prospect.get('emails_sent', 0) + 1
            
            return True
            
        except Exception as e:
            logger.error(f"  ❌ Erreur envoi email: {e}")
            return False
    
    def save_to_sheets(self):
        """Sauvegarder dans Google Sheets"""
        if not self.prospects:
            return
        
        logger.info(f"💾 Sauvegarde de {len(self.prospects)} prospects...")
        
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
                
                # Créer ou ouvrir sheet B2B
                try:
                    sheet = spreadsheet.worksheet('🎯 B2B Prospects')
                except:
                    sheet = spreadsheet.add_worksheet('🎯 B2B Prospects', rows=200, cols=12)
                    headers = [
                        'Date Scraping', 'Type', 'Nom', 'Website', 'Email',
                        'Téléphone', 'Description', 'Source', 'Statut',
                        'Dernier Contact', 'Emails Envoyés', 'Notes'
                    ]
                    sheet.append_row(headers)
                
                # Ajouter les prospects
                for prospect in self.prospects:
                    row = [
                        prospect['scraped_at'],
                        prospect['type'],
                        prospect['name'],
                        prospect['website'],
                        prospect.get('email', ''),
                        prospect.get('phone', ''),
                        prospect.get('description', ''),
                        prospect['source'],
                        prospect['status'],
                        prospect.get('last_contact', ''),
                        prospect.get('emails_sent', 0),
                        ''
                    ]
                    sheet.append_row(row)
                
                logger.info("✅ Prospects sauvegardés dans Google Sheets")
                
            except Exception as e:
                logger.error(f"❌ Erreur ouverture sheet: {e}")
        
        except Exception as e:
            logger.error(f"❌ Erreur Google Sheets: {e}")
    
    def run_scraping(self):
        """Exécuter le scraping complet"""
        logger.info("=" * 60)
        logger.info("🎯 B2B PROSPECTION - Scraping")
        logger.info("=" * 60)
        
        # Scraping
        wedding_planners = self.scrape_wedding_planners()
        venues = self.scrape_venues()
        agencies = self.scrape_event_agencies()
        
        # Consolidation
        self.prospects = wedding_planners + venues + agencies
        
        # Dédupliquer par website
        seen = set()
        unique_prospects = []
        
        for p in self.prospects:
            if p['website'] not in seen:
                seen.add(p['website'])
                unique_prospects.append(p)
        
        self.prospects = unique_prospects
        
        logger.info(f"\n📊 Total prospects uniques: {len(self.prospects)}")
        
        # Enrichissement (limite à 20 pour ne pas surcharger)
        logger.info("\n🔍 Enrichissement des prospects...")
        
        for i, prospect in enumerate(self.prospects[:20], 1):
            logger.info(f"\n[{i}/20] {prospect['name']}")
            self.enrich_prospect(prospect)
            time.sleep(3)  # Pause entre requêtes
        
        # Sauvegarde
        self.save_to_sheets()
        
        # Sauvegarde JSON
        with open(BASE_DIR / 'data' / 'b2b_prospects.json', 'w', encoding='utf-8') as f:
            json.dump(self.prospects, f, ensure_ascii=False, indent=2)
        
        logger.info("\n✅ Scraping terminé!")
        logger.info(f"📁 Données sauvegardées dans data/b2b_prospects.json")
    
    def run_outreach(self, max_emails: int = 10):
        """Exécuter la campagne d'outreach"""
        logger.info("=" * 60)
        logger.info("📧 B2B OUTREACH - Campagne emails")
        logger.info("=" * 60)
        
        # Charger prospects
        prospects_file = BASE_DIR / 'data' / 'b2b_prospects.json'
        
        if not prospects_file.exists():
            logger.error("❌ Fichier prospects introuvable. Lancez d'abord run_scraping()")
            return
        
        with open(prospects_file, 'r', encoding='utf-8') as f:
            all_prospects = json.load(f)
        
        # Filtrer prospects avec email et status "Nouveau"
        to_contact = [p for p in all_prospects if p.get('email') and p['status'] == 'Nouveau']
        
        logger.info(f"📊 {len(to_contact)} prospects à contacter")
        
        # Envoyer emails (limité)
        sent = 0
        
        for prospect in to_contact[:max_emails]:
            # Générer email
            email_content = self.generate_email(prospect, sequence_step=1)
            
            # Envoyer
            if self.send_email(prospect, email_content):
                sent += 1
                time.sleep(5)  # Pause entre emails
        
        logger.info(f"\n✅ {sent} emails envoyés")
        
        # Sauvegarder état mis à jour
        with open(prospects_file, 'w', encoding='utf-8') as f:
            json.dump(all_prospects, f, ensure_ascii=False, indent=2)
        
        self.prospects = to_contact[:max_emails]
        self.save_to_sheets()


if __name__ == "__main__":
    prospector = B2BProspector()
    
    import sys
    
    if len(sys.argv) > 1:
        mode = sys.argv[1]
        
        if mode == 'scraping':
            prospector.run_scraping()
        elif mode == 'outreach':
            max_emails = int(sys.argv[2]) if len(sys.argv) > 2 else 10
            prospector.run_outreach(max_emails=max_emails)
        else:
            print("Usage: python b2b_outreach.py [scraping|outreach] [max_emails]")
    else:
        print("Usage: python b2b_outreach.py [scraping|outreach] [max_emails]")
