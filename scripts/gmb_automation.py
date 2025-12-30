#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
GMB Automation - Google My Business Post Generator
Génération automatique de posts pour Google My Business
"""

import os
import random
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict

# Imports
try:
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
        logging.FileHandler(BASE_DIR / 'logs' / 'gmb.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class GMBPostGenerator:
    """Générateur de posts pour Google My Business"""
    
    def __init__(self):
        self.business_name = os.getenv('BUSINESS_NAME', 'Photobooth-92')
        self.website = os.getenv('BUSINESS_WEBSITE', 'https://photobooth-92.fr')
        self.phone = os.getenv('BUSINESS_PHONE', '')
        
        # Templates de posts
        self.templates = self._load_templates()
        
        logger.info("🚀 GMBPostGenerator initialisé")
    
    def _load_templates(self) -> Dict[str, List[Dict]]:
        """Chargement des templates de posts"""
        
        templates = {
            'promotion': [
                {
                    'summary': '🎉 Offre Spéciale Week-end !',
                    'text': '📸 Profitez de -15% sur votre réservation de photobooth pour les événements ce week-end !\n\n✨ Photos illimitées\n🎨 Personnalisation gratuite\n📦 Livraison en Île-de-France\n\n👉 Réservez maintenant !',
                    'cta': 'BOOK',
                    'url': self.website
                },
                {
                    'summary': '💝 Promo Mariage 2025',
                    'text': 'Vous vous mariez en 2025 ? 🤵👰\n\n💫 -20% sur nos formules mariage si vous réservez ce mois-ci !\n\nNotre photobooth premium inclut :\n✅ Animations personnalisées\n✅ Livre d\'or digital\n✅ Partage instantané réseaux sociaux\n\n📞 Contactez-nous vite !',
                    'cta': 'CALL',
                    'url': self.website
                },
                {
                    'summary': '🎊 Anniversaire Approche ?',
                    'text': 'Organisez un anniversaire INOUBLIABLE ! 🎂\n\n🎁 -10% sur votre première réservation\n\nLe photobooth parfait pour :\n• Anniversaires adultes\n• Fêtes d\'enfants\n• Sweet 16/18\n• Tous vos événements !\n\n✨ Souvenirs garantis !',
                    'cta': 'BOOK',
                    'url': self.website
                },
                {
                    'summary': '💼 Événement Entreprise ?',
                    'text': 'Dynamisez vos événements professionnels ! 🚀\n\n📊 Offre spéciale CE & Entreprises\n\nIdéal pour :\n✓ Séminaires\n✓ Team building\n✓ Fêtes d\'entreprise\n✓ Salons & stands\n\nDevis personnalisé sous 24h ! 📧',
                    'cta': 'LEARN_MORE',
                    'url': self.website
                }
            ],
            
            'social_proof': [
                {
                    'summary': '⭐ Merci pour vos avis !',
                    'text': '🙏 Un ÉNORME merci à tous nos clients pour leurs retours positifs !\n\n💬 "Le photobooth a été le hit de notre mariage !" - Marie & Thomas\n\n📸 Plus de 50 mariages animés cette année en Île-de-France.\n\nVotre événement mérite le meilleur ! ✨',
                    'cta': 'LEARN_MORE',
                    'url': self.website
                },
                {
                    'summary': '🎊 Événement Réussi !',
                    'text': 'Retour sur un anniversaire INCROYABLE samedi dernier ! 🎂\n\n✨ 120 invités ravis\n📸 Plus de 500 photos prises\n😄 Des sourires toute la soirée\n💯 Une ambiance du feu !\n\nMerci Sophie pour ta confiance !\n\nProchain événement à immortaliser ? 👉',
                    'cta': 'BOOK',
                    'url': self.website
                },
                {
                    'summary': '💯 Clients Satisfaits !',
                    'text': '🌟 4.9/5 étoiles - Merci pour votre confiance !\n\n"Animation top, équipe pro, rendu parfait !"\n"Photos de qualité, service impeccable !"\n"Mes invités ont ADORÉ le photobooth !"\n\nRejoignez nos clients satisfaits ! 🎉',
                    'cta': 'CALL',
                    'url': self.website
                },
                {
                    'summary': '🏆 100% Satisfaction Client',
                    'text': '❤️ Ce qui fait notre différence :\n\n✓ Matériel professionnel haut de gamme\n✓ Installation & démontage inclus\n✓ Animateur présent toute la soirée\n✓ Accessoires variés et originaux\n✓ Impressions illimitées\n\n📊 100% de nos clients nous recommandent !',
                    'cta': 'LEARN_MORE',
                    'url': self.website
                }
            ],
            
            'educational': [
                {
                    'summary': '💡 Pourquoi un photobooth ?',
                    'text': '🤔 5 raisons de louer un photobooth :\n\n1️⃣ Animation interactive pour TOUS les âges\n2️⃣ Souvenirs physiques instantanés\n3️⃣ Boost l\'ambiance de votre soirée\n4️⃣ Contenu parfait pour réseaux sociaux\n5️⃣ Livre d\'or original et fun\n\nUn investissement qui fait la différence ! 🎉',
                    'cta': 'LEARN_MORE',
                    'url': self.website
                },
                {
                    'summary': '📅 Quand réserver ?',
                    'text': '⏰ Le meilleur moment pour réserver ?\n\n🎯 IDÉALEMENT : 2-3 mois avant\n⚠️ MINIMUM : 3-4 semaines\n\n💡 Les week-ends de mai à septembre partent VITE !\n\nNe prenez pas de risque, anticipez ! 📞',
                    'cta': 'BOOK',
                    'url': self.website
                },
                {
                    'summary': '🎨 Personnalisation ?',
                    'text': 'Votre événement est UNIQUE ! 🌟\n\nPersonnalisez TOUT :\n✓ Design des tirages photos\n✓ Fond vert ou backdrop\n✓ Accessoires thématiques\n✓ Filtres et cadres\n✓ Messages personnalisés\n\nVotre imagination, notre réalisation ! 🎭',
                    'cta': 'LEARN_MORE',
                    'url': self.website
                },
                {
                    'summary': '📸 Comment ça marche ?',
                    'text': 'Simple comme bonjour ! 😊\n\n1️⃣ Choisissez vos accessoires\n2️⃣ Posez devant l\'objectif\n3️⃣ Souriez ! 📸\n4️⃣ Récupérez vos photos en 10 secondes\n5️⃣ Partagez sur les réseaux sociaux\n\nFun garanti pour tous vos invités ! 🎉',
                    'cta': 'LEARN_MORE',
                    'url': self.website
                }
            ],
            
            'seasonal': [
                {
                    'summary': '🎄 Saison des fêtes !',
                    'text': 'Les fêtes de fin d\'année approchent ! 🎊\n\nNotre photobooth est PARFAIT pour :\n🎅 Fêtes d\'entreprise\n🎉 Réveillons privés\n🎁 Événements familiaux\n🥂 Soirées du Nouvel An\n\nDéjà 80% des dates réservées !\n⚡ Réservez MAINTENANT !',
                    'cta': 'CALL',
                    'url': self.website
                },
                {
                    'summary': '☀️ Saison des mariages !',
                    'text': '👰🤵 La saison des mariages bat son plein !\n\n📅 Notre planning se remplit VITE :\n• Juin-Juillet : 90% réservés\n• Août-Septembre : 70% réservés\n• Octobre : encore disponible !\n\nNe ratez pas LA star de votre mariage ! 💕',
                    'cta': 'BOOK',
                    'url': self.website
                },
                {
                    'summary': '🌸 Printemps 2025',
                    'text': 'Le printemps arrive ! 🌷\n\nLa haute saison des événements commence :\n• Mariages\n• Communions\n• Anniversaires\n• Fêtes de famille\n\n🔥 Mars à juin : forte demande !\n\nAnticipez votre réservation dès maintenant ! 📞',
                    'cta': 'BOOK',
                    'url': self.website
                },
                {
                    'summary': '🎃 Halloween Approche',
                    'text': 'Halloween arrive ! 👻\n\nOrganisez une soirée TERRIFIANTE !\n\n🎃 Accessoires spécial Halloween\n🕸️ Décors effrayants\n👹 Filtres thématiques\n🦇 Ambiance garantie\n\nRéservez votre photobooth hanté ! 😱',
                    'cta': 'BOOK',
                    'url': self.website
                }
            ],
            
            'showcase': [
                {
                    'summary': '📸 Notre photobooth premium',
                    'text': '✨ Découvrez notre photobooth haut de gamme !\n\n🎨 Design moderne et élégant\n📱 Écran tactile HD\n🖨️ Impressions instantanées illimitées\n🎭 100+ props et accessoires\n💡 Éclairage professionnel LED\n🎵 Playlist personnalisée\n\nLe must-have pour votre événement ! 🔥',
                    'cta': 'LEARN_MORE',
                    'url': self.website
                },
                {
                    'summary': '🎯 Nos Formules',
                    'text': 'Des formules adaptées à TOUS vos besoins ! 💼\n\n🥉 ESSENTIEL : 3h - Idéal petits événements\n🥈 PREMIUM : 5h - Le best-seller !\n🥇 PRESTIGE : 7h - Pour les grandes occasions\n💎 SUR-MESURE : Devis personnalisé\n\nContactez-nous pour un devis gratuit ! 📧',
                    'cta': 'CALL',
                    'url': self.website
                },
                {
                    'summary': '🎁 Nos Options',
                    'text': 'Boostez votre expérience ! 🚀\n\n🎥 Vidéo boomerang\n📱 Partage réseaux sociaux instantané\n📖 Livre d\'or digital\n🎨 Fond vert (incrustations)\n💌 Envoi photos par email\n🎭 Props premium\n\nCréez VOTRE formule idéale ! ✨',
                    'cta': 'LEARN_MORE',
                    'url': self.website
                },
                {
                    'summary': '🌟 Zone de Couverture',
                    'text': 'Nous intervenons dans TOUTE l\'Île-de-France ! 🗺️\n\n📍 Hauts-de-Seine (92)\n📍 Paris et proche banlieue\n📍 Yvelines (78)\n📍 Essonne (91)\n📍 Val-de-Marne (94)\n\nLivraison & installation incluses ! 🚚',
                    'cta': 'CALL',
                    'url': self.website
                }
            ],
            
            'urgency': [
                {
                    'summary': '⚡ Dernières Dates Disponibles',
                    'text': 'ATTENTION : Places limitées ! ⏰\n\nIl ne reste que quelques créneaux pour :\n📅 Ce mois-ci : 3 dates\n📅 Le mois prochain : 8 dates\n\n🔥 Les week-ends partent TRÈS vite !\n\nRéservez MAINTENANT avant qu\'il ne soit trop tard ! 📞',
                    'cta': 'CALL',
                    'url': self.website
                },
                {
                    'summary': '🎯 Week-end Complet !',
                    'text': '⚠️ Week-end prochain COMPLET !\n\nMais il reste des disponibilités :\n✅ En semaine\n✅ Dimanches après-midi\n✅ Mois suivant\n\nNe tardez pas pour votre événement ! ⏰',
                    'cta': 'BOOK',
                    'url': self.website
                }
            ]
        }
        
        return templates
    
    def generate_post(self, category: str = None) -> Dict:
        """Génération d'un post aléatoire"""
        
        if category and category in self.templates:
            templates = self.templates[category]
        else:
            # Sélection aléatoire d'une catégorie
            category = random.choice(list(self.templates.keys()))
            templates = self.templates[category]
        
        post = random.choice(templates).copy()
        post['category'] = category
        post['generated_at'] = datetime.now().isoformat()
        
        logger.info(f"📝 Post généré - Catégorie: {category}")
        logger.info(f"   Titre: {post['summary']}")
        
        return post
    
    def generate_schedule(self, num_posts: int = 6, days_ahead: int = 14) -> List[Dict]:
        """Génération d'un planning de posts"""
        
        logger.info(f"📅 Génération de {num_posts} posts sur {days_ahead} jours...")
        
        posts = []
        categories_used = []
        
        # Répartition des catégories
        categories = list(self.templates.keys())
        
        for i in range(num_posts):
            # Éviter de répéter les catégories
            available_cats = [c for c in categories if c not in categories_used[-2:]]
            if not available_cats:
                available_cats = categories
            
            category = random.choice(available_cats)
            categories_used.append(category)
            
            post = self.generate_post(category)
            
            # Date de publication suggérée (répartition équitable)
            days_offset = int((i / num_posts) * days_ahead)
            publish_date = (datetime.now() + timedelta(days=days_offset)).strftime('%Y-%m-%d')
            
            # Heure aléatoire entre 9h et 18h
            hour = random.randint(9, 18)
            publish_time = f"{hour:02d}:00"
            
            post['suggested_date'] = publish_date
            post['suggested_time'] = publish_time
            post['suggested_datetime'] = f"{publish_date} {publish_time}"
            post['status'] = 'À publier'
            
            posts.append(post)
            
            logger.info(f"   [{i+1}/{num_posts}] {publish_date} {publish_time} - {post['summary']}")
        
        return posts
    
    def save_to_json(self, posts: List[Dict], filename: str = None):
        """Sauvegarde des posts en JSON"""
        
        if not filename:
            filename = f"gmb_posts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = BASE_DIR / 'data' / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(posts, f, ensure_ascii=False, indent=2)
        
        logger.info(f"💾 Posts sauvegardés: {filepath}")
        
        return filepath
    
    def save_to_sheets(self, posts: List[Dict]):
        """Sauvegarde des posts dans Google Sheets"""
        
        logger.info("💾 Sauvegarde des posts dans Google Sheets...")
        
        try:
            creds_path = BASE_DIR / 'credentials' / 'google_credentials.json'
            
            if not creds_path.exists():
                logger.error(f"❌ Fichier credentials introuvable")
                return False
            
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            creds = ServiceAccountCredentials.from_json_keyfile_name(str(creds_path), scope)
            client = gspread.authorize(creds)
            
            sheet_name = os.getenv('GOOGLE_SHEET_NAME', 'Photobooth_Leads')
            
            # Ouvrir la sheet principale
            try:
                spreadsheet = client.open(sheet_name)
            except:
                logger.error(f"❌ Impossible d'ouvrir la sheet: {sheet_name}")
                return False
            
            # Chercher ou créer la sheet "Posts GMB"
            try:
                sheet = spreadsheet.worksheet('Posts GMB')
                logger.info("  ✓ Sheet 'Posts GMB' trouvée")
            except:
                logger.info("  📝 Création de la sheet 'Posts GMB'")
                sheet = spreadsheet.add_worksheet('Posts GMB', rows=100, cols=10)
                
                headers = [
                    'Date Prévue', 'Heure', 'Statut', 'Catégorie',
                    'Titre', 'Texte', 'CTA', 'URL',
                    'Date Publication', 'Performance'
                ]
                sheet.append_row(headers)
            
            # Ajout des posts
            for post in posts:
                row = [
                    post['suggested_date'],
                    post['suggested_time'],
                    post['status'],
                    post['category'],
                    post['summary'],
                    post['text'],
                    post['cta'],
                    post['url'],
                    '',  # Date publication réelle
                    ''   # Performance
                ]
                sheet.append_row(row)
            
            logger.info(f"✅ {len(posts)} posts ajoutés à Google Sheets!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur Google Sheets: {e}")
            return False
    
    def run(self, num_posts: int = 6):
        """Exécution complète"""
        
        logger.info("=" * 60)
        logger.info("🚀 GÉNÉRATION DE POSTS GMB")
        logger.info(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 60)
        
        # Génération
        posts = self.generate_schedule(num_posts=num_posts)
        
        # Sauvegarde
        self.save_to_json(posts)
        self.save_to_sheets(posts)
        
        logger.info("=" * 60)
        logger.info("✅ Génération terminée!")
        logger.info(f"📝 {num_posts} posts créés")
        logger.info("=" * 60)
        
        return posts


if __name__ == "__main__":
    generator = GMBPostGenerator()
    
    # Génération de 6 posts (3 semaines de contenu à 2 posts/semaine)
    posts = generator.run(num_posts=6)
    
    print("\n" + "=" * 60)
    print("📋 APERÇU DES POSTS GÉNÉRÉS")
    print("=" * 60)
    
    for i, post in enumerate(posts, 1):
        print(f"\n{i}. {post['suggested_date']} {post['suggested_time']}")
        print(f"   Catégorie: {post['category']}")
        print(f"   Titre: {post['summary']}")
        print(f"   Texte: {post['text'][:100]}...")
        print(f"   CTA: {post['cta']}")
