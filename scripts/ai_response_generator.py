#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
AI Response Generator
Génération de réponses ultra-personnalisées avec GPT-4
"""

import os
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

# Imports
try:
    from openai import OpenAI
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
        logging.FileHandler(BASE_DIR / 'logs' / 'ai_responses.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class AIResponseGenerator:
    """Générateur de réponses IA personnalisées"""
    
    def __init__(self):
        api_key = os.getenv('OPENAI_API_KEY')
        
        if not api_key:
            logger.error("❌ OPENAI_API_KEY non définie dans .env")
            raise ValueError("OPENAI_API_KEY requise")
        
        self.client = OpenAI(api_key=api_key)
        self.model = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
        
        # Informations business
        self.business_name = os.getenv('BUSINESS_NAME', 'Photobooth-92')
        self.website = os.getenv('BUSINESS_WEBSITE', 'https://photobooth-92.fr')
        self.phone = os.getenv('BUSINESS_PHONE', '')
        
        # Contexte métier
        self.business_context = f"""
Tu es Omar, gérant de {self.business_name}, une entreprise de location de photobooths premium en Île-de-France (Hauts-de-Seine).

Nos services :
- Photobooths haut de gamme avec écran tactile HD
- Impressions photo instantanées illimitées
- 100+ accessoires et props variés
- Personnalisation complète (cadres, filtres, messages)
- Livre d'or digital
- Partage instantané sur réseaux sociaux
- Installation et animation incluses
- Livraison en Île-de-France

Notre positionnement :
- Premium mais accessible
- Service client réactif et professionnel
- Matériel moderne et fiable
- Expérience utilisateur fluide

Types d'événements :
- Mariages (notre cœur de métier)
- Anniversaires
- Événements d'entreprise
- Soirées privées
- Salons et stands

Zone d'intervention : Île-de-France, spécialement Hauts-de-Seine (92)

Contact :
- Website : {self.website}
- Téléphone : {self.phone}
        """
        
        logger.info("🤖 AIResponseGenerator initialisé")
    
    def generate_forum_response(
        self,
        lead: Dict,
        tone: str = 'friendly'
    ) -> Optional[str]:
        """Générer une réponse pour un post de forum"""
        
        logger.info(f"🤖 Génération réponse forum (Score: {lead.get('score', 0)})")
        
        # Contexte du lead
        lead_context = f"""
Post original :
Titre : {lead.get('title', '')}
Contenu : {lead.get('content', '')}
Auteur : {lead.get('author', 'Inconnu')}
Source : {lead.get('source', '')}

Informations détectées :
- Date événement mentionnée : {'Oui' if lead.get('has_date') else 'Non'}
- Budget mentionné : {'Oui' if lead.get('has_budget') else 'Non'}
- Localisation IDF/92 : {lead.get('location', 'Non spécifié')}
- Intent d'achat : {'Oui' if lead.get('has_intent') else 'Non'}
- Urgence : {'Oui' if lead.get('is_urgent') else 'Non'}
- Contact fourni : {'Oui' if lead.get('has_contact') else 'Non'}

Score de qualification : {lead.get('score', 0)}/200
        """
        
        # Prompt selon le score
        if lead.get('score', 0) >= 120:
            # Lead chaud - Réponse détaillée
            prompt = f"""
{self.business_context}

{lead_context}

Génère une réponse DÉTAILLÉE et PERSONNALISÉE pour ce post de forum.

Instructions :
1. Commence par un salut amical et mentionne l'auteur si son prénom est détectable
2. Montre que tu as LU et COMPRIS sa demande spécifique
3. Propose concrètement tes services en mentionnant :
   - Les points qui correspondent à ses besoins
   - Une offre ou info pertinente
4. Donne un call-to-action clair (visite site ou appel)
5. Ton : {tone}, professionnel mais chaleureux
6. Longueur : 80-120 mots
7. Ne pas être trop commercial, apporter de la valeur
8. Finir par une signature simple

Ne mentionne PAS que c'est une IA qui écrit.
            """
        
        elif lead.get('score', 0) >= 60:
            # Lead moyen - Réponse courte
            prompt = f"""
{self.business_context}

{lead_context}

Génère une réponse COURTE et NATURELLE pour ce post de forum.

Instructions :
1. Salutation simple
2. Indique brièvement que tu proposes des photobooths en IDF
3. Suggère de visiter le site ou contacter
4. Ton : {tone}, naturel et pas pushy
5. Longueur : 40-60 mots
6. Signature simple

Ne sois PAS trop commercial.
            """
        
        else:
            # Lead faible - Réponse très courte
            prompt = f"""
Génère une réponse TRÈS COURTE (20-30 mots) pour proposer des services de photobooth en Île-de-France.
Ton : {tone}, naturel.
Inclure : {self.website}
            """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu es un expert en rédaction de messages engageants et personnalisés pour des forums."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=300
            )
            
            generated_text = response.choices[0].message.content.strip()
            
            logger.info(f"  ✅ Réponse générée ({len(generated_text)} caractères)")
            logger.debug(f"  Réponse : {generated_text[:100]}...")
            
            return generated_text
            
        except Exception as e:
            logger.error(f"  ❌ Erreur OpenAI: {e}")
            return None
    
    def generate_email_response(
        self,
        prospect: Dict,
        sequence_step: int = 1
    ) -> Optional[Dict]:
        """Générer un email personnalisé"""
        
        logger.info(f"📧 Génération email (Step {sequence_step})")
        
        prospect_context = f"""
Prospect :
- Type : {prospect.get('type', '')}
- Nom : {prospect.get('name', '')}
- Website : {prospect.get('website', '')}
- Description : {prospect.get('description', '')}
        """
        
        if sequence_step == 1:
            # Premier contact
            prompt = f"""
{self.business_context}

{prospect_context}

Génère un EMAIL DE PREMIER CONTACT professionnel pour proposer un partenariat B2B.

Structure :
1. Objet email (max 50 caractères)
2. Corps de l'email :
   - Présentation rapide (1 phrase)
   - Proposition de partenariat claire
   - Avantages pour le prospect (2-3 points)
   - Call-to-action (demande d'échange)
   - Signature professionnelle

Ton : Professionnel mais chaleureux
Longueur : 100-150 mots
Objectif : Obtenir un rendez-vous ou échange téléphonique

Format de sortie :
OBJET: [objet]
CORPS:
[corps de l'email]
            """
        
        elif sequence_step == 2:
            # Relance J+3
            prompt = f"""
Génère un EMAIL DE RELANCE (3 jours après premier contact).

Prospect : {prospect.get('name')}

Structure :
1. Objet : Référence au premier email
2. Corps :
   - Rappel courtois
   - Compréhension qu'il/elle est occupé(e)
   - Proposition de quick call (10 min)
   - Réitération de la valeur

Ton : Courtois, pas insistant
Longueur : 60-80 mots

Format :
OBJET: [objet]
CORPS:
[corps]
            """
        
        else:
            # Dernière tentative J+7
            prompt = f"""
Génère un DERNIER EMAIL DE RELANCE (7 jours après).

Prospect : {prospect.get('name')}

Structure :
1. Objet : Indication que c'est la dernière tentative
2. Corps :
   - C'est le dernier message
   - Porte ouverte pour le futur
   - Pas de pression
   - Cordial

Ton : Amical, compréhensif
Longueur : 40-60 mots

Format :
OBJET: [objet]
CORPS:
[corps]
            """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu es un expert en cold emailing B2B avec un fort taux de réponse."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=400
            )
            
            generated_text = response.choices[0].message.content.strip()
            
            # Parser objet et corps
            lines = generated_text.split('\n')
            
            subject = ""
            body = []
            in_body = False
            
            for line in lines:
                if line.startswith('OBJET:'):
                    subject = line.replace('OBJET:', '').strip()
                elif line.startswith('CORPS:'):
                    in_body = True
                elif in_body:
                    body.append(line)
            
            result = {
                'subject': subject,
                'body': '\n'.join(body).strip()
            }
            
            logger.info(f"  ✅ Email généré")
            logger.info(f"  Objet: {subject}")
            
            return result
            
        except Exception as e:
            logger.error(f"  ❌ Erreur OpenAI: {e}")
            return None
    
    def generate_social_media_response(
        self,
        post: Dict,
        platform: str = 'facebook'
    ) -> Optional[str]:
        """Générer une réponse pour réseaux sociaux"""
        
        logger.info(f"💬 Génération réponse {platform}")
        
        post_context = f"""
Post :
Auteur : {post.get('author', '')}
Texte : {post.get('text', '')}
Plateforme : {platform}
Score : {post.get('score', 0)}
        """
        
        prompt = f"""
{self.business_context}

{post_context}

Génère une RÉPONSE COURTE ET NATURELLE pour ce post {platform}.

Instructions :
1. Ton conversationnel et amical
2. Apporte de la valeur (pas juste "intéressé?")
3. Mentionne brièvement le service
4. Inclure website : {self.website}
5. Maximum 50 mots
6. Utiliser 1-2 emojis pertinents

Pas de "Je suis une IA" ou méta-commentaires.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu es expert en engagement sur réseaux sociaux."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=150
            )
            
            generated_text = response.choices[0].message.content.strip()
            
            logger.info(f"  ✅ Réponse générée")
            
            return generated_text
            
        except Exception as e:
            logger.error(f"  ❌ Erreur OpenAI: {e}")
            return None
    
    def batch_generate_responses(self, leads: list) -> dict:
        """Générer des réponses en batch pour plusieurs leads"""
        
        logger.info(f"🔄 Génération batch pour {len(leads)} leads")
        
        results = {
            'success': [],
            'failed': []
        }
        
        for i, lead in enumerate(leads, 1):
            logger.info(f"\n[{i}/{len(leads)}] {lead.get('title', '')[:50]}...")
            
            response = self.generate_forum_response(lead)
            
            if response:
                lead['ai_response'] = response
                lead['response_generated_at'] = datetime.now().isoformat()
                results['success'].append(lead)
            else:
                results['failed'].append(lead)
        
        logger.info(f"\n✅ Batch terminé:")
        logger.info(f"   Succès : {len(results['success'])}")
        logger.info(f"   Échecs : {len(results['failed'])}")
        
        return results
    
    def update_sheets_with_responses(self, leads_with_responses: list):
        """Mettre à jour Google Sheets avec les réponses générées"""
        
        logger.info(f"💾 Mise à jour Google Sheets...")
        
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
            
            spreadsheet = client.open(sheet_name)
            
            # Créer ou ouvrir sheet AI Responses
            try:
                sheet = spreadsheet.worksheet('🤖 AI Responses')
            except:
                sheet = spreadsheet.add_worksheet('🤖 AI Responses', rows=200, cols=8)
                headers = [
                    'Date', 'Source', 'Titre', 'Score',
                    'URL', 'Réponse Générée', 'Statut', 'Notes'
                ]
                sheet.append_row(headers)
            
            # Ajouter les réponses
            for lead in leads_with_responses:
                row = [
                    lead.get('response_generated_at', ''),
                    lead.get('source', ''),
                    lead.get('title', ''),
                    lead.get('score', 0),
                    lead.get('url', ''),
                    lead.get('ai_response', ''),
                    'À envoyer',
                    ''
                ]
                sheet.append_row(row)
            
            logger.info("✅ Google Sheets mis à jour")
            
        except Exception as e:
            logger.error(f"❌ Erreur Google Sheets: {e}")


if __name__ == "__main__":
    # Test
    generator = AIResponseGenerator()
    
    # Exemple de lead
    test_lead = {
        'title': 'Cherche photobooth pour mariage en juin',
        'content': 'Bonjour, je me marie le 15 juin 2025 dans les Hauts-de-Seine et je cherche un photobooth sympa pour animer la soirée. Budget autour de 500€. Des recommandations ?',
        'author': 'Marie',
        'source': 'Mariages.net',
        'score': 150,
        'has_date': True,
        'has_budget': True,
        'location': '92',
        'has_intent': True,
        'is_urgent': False,
        'has_contact': False
    }
    
    print("\n" + "="*60)
    print("🧪 TEST - Génération réponse forum")
    print("="*60)
    
    response = generator.generate_forum_response(test_lead)
    
    if response:
        print("\n📝 Réponse générée :")
        print("-" * 60)
        print(response)
        print("-" * 60)
