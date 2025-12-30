#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Dashboard Setup - Configuration Google Sheets
Création du dashboard de suivi complet
"""

import os
import logging
from datetime import datetime
from pathlib import Path

# Imports
try:
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
    from dotenv import load_dotenv
except ImportError as e:
    print(f"❌ Erreur import: {e}")
    exit(1)

# Configuration
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def setup_dashboard():
    """Création complète du dashboard Google Sheets"""
    
    logger.info("=" * 60)
    logger.info("🚀 CRÉATION DU DASHBOARD GOOGLE SHEETS")
    logger.info("=" * 60)
    
    try:
        # Authentification
        creds_path = BASE_DIR / 'credentials' / 'google_credentials.json'
        
        if not creds_path.exists():
            logger.error(f"❌ Fichier credentials introuvable: {creds_path}")
            logger.info("\nComment obtenir google_credentials.json:")
            logger.info("1. Aller sur: https://console.cloud.google.com/")
            logger.info("2. Créer un projet")
            logger.info("3. Activer Google Sheets API")
            logger.info("4. Créer un Service Account")
            logger.info("5. Télécharger le JSON")
            logger.info("6. Renommer en 'google_credentials.json'")
            logger.info("7. Placer dans credentials/")
            return None
        
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        creds = ServiceAccountCredentials.from_json_keyfile_name(str(creds_path), scope)
        client = gspread.authorize(creds)
        
        logger.info("✅ Authentification Google réussie")
        
        # Nom de la sheet
        sheet_name = os.getenv('GOOGLE_SHEET_NAME', 'Photobooth_Leads')
        
        # Création du spreadsheet
        logger.info(f"📝 Création du spreadsheet: {sheet_name}")
        
        try:
            spreadsheet = client.open(sheet_name)
            logger.info(f"⚠️ Spreadsheet existe déjà: {spreadsheet.url}")
            user_input = input("Voulez-vous le recréer? (oui/non): ").strip().lower()
            if user_input != 'oui':
                logger.info("❌ Opération annulée")
                return spreadsheet.url
            
            # Supprimer l'ancien
            client.del_spreadsheet(spreadsheet.id)
            logger.info("🗑️ Ancien spreadsheet supprimé")
        except:
            pass
        
        # Créer le nouveau spreadsheet
        spreadsheet = client.create(sheet_name)
        
        # Partager avec l'utilisateur
        user_email = os.getenv('GOOGLE_USER_EMAIL')
        if user_email:
            spreadsheet.share(user_email, perm_type='user', role='writer')
            logger.info(f"✉️ Spreadsheet partagé avec: {user_email}")
        else:
            logger.warning("⚠️ GOOGLE_USER_EMAIL non défini dans .env")
        
        logger.info(f"✅ Spreadsheet créé: {spreadsheet.url}")
        
        # ==========================================
        # SHEET 1: Leads
        # ==========================================
        logger.info("\n📊 Configuration Sheet 1: Leads")
        
        sheet_leads = spreadsheet.sheet1
        sheet_leads.update_title('📊 Leads')
        
        headers_leads = [
            'Date Scraping', 'Source', 'Score', 'Titre', 'Contenu',
            'Auteur', 'Date Post', 'URL', 'A Date', 'A Budget',
            'Localisation', 'A Intent', 'Urgent', 'A Contact',
            'Statut', 'Date Contact', 'Notes'
        ]
        sheet_leads.append_row(headers_leads)
        
        # Formatage header
        sheet_leads.format('A1:Q1', {
            'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.8},
            'textFormat': {
                'bold': True,
                'foregroundColor': {'red': 1, 'green': 1, 'blue': 1},
                'fontSize': 11
            },
            'horizontalAlignment': 'CENTER',
            'verticalAlignment': 'MIDDLE'
        })
        
        # Largeur des colonnes
        sheet_leads.set_column_width(1, 1, 150)   # Date
        sheet_leads.set_column_width(2, 2, 120)   # Source
        sheet_leads.set_column_width(3, 3, 80)    # Score
        sheet_leads.set_column_width(4, 4, 300)   # Titre
        sheet_leads.set_column_width(5, 5, 400)   # Contenu
        sheet_leads.set_column_width(8, 8, 300)   # URL
        
        # Freeze header
        sheet_leads.freeze(rows=1)
        
        logger.info("✅ Sheet 'Leads' configurée")
        
        # ==========================================
        # SHEET 2: Stats Quotidiennes
        # ==========================================
        logger.info("\n📈 Configuration Sheet 2: Stats Quotidiennes")
        
        sheet_stats = spreadsheet.add_worksheet('📈 Stats Quotidiennes', rows=100, cols=12)
        
        headers_stats = [
            'Date', 'Leads Détectés', 'Leads Chauds (≥120)', 'Score Moyen',
            'Taux Conversion (%)', 'Nouveaux Avis GMB', 'Posts GMB Publiés',
            'Contacts Envoyés', 'Réponses Reçues', 'Réservations', 
            'CA (€)', 'ROI (%)'
        ]
        sheet_stats.append_row(headers_stats)
        
        # Formatage
        sheet_stats.format('A1:L1', {
            'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.8},
            'textFormat': {
                'bold': True,
                'foregroundColor': {'red': 1, 'green': 1, 'blue': 1},
                'fontSize': 11
            },
            'horizontalAlignment': 'CENTER'
        })
        
        # Ajouter ligne du jour
        today = datetime.now().strftime('%Y-%m-%d')
        sheet_stats.append_row([today, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
        
        sheet_stats.freeze(rows=1)
        
        logger.info("✅ Sheet 'Stats Quotidiennes' configurée")
        
        # ==========================================
        # SHEET 3: Posts GMB Plannifiés
        # ==========================================
        logger.info("\n📝 Configuration Sheet 3: Posts GMB")
        
        sheet_gmb = spreadsheet.add_worksheet('📝 Posts GMB', rows=100, cols=10)
        
        headers_gmb = [
            'Date Prévue', 'Heure', 'Statut', 'Catégorie',
            'Titre', 'Texte', 'CTA', 'URL',
            'Date Publication', 'Performance'
        ]
        sheet_gmb.append_row(headers_gmb)
        
        sheet_gmb.format('A1:J1', {
            'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.8},
            'textFormat': {
                'bold': True,
                'foregroundColor': {'red': 1, 'green': 1, 'blue': 1},
                'fontSize': 11
            },
            'horizontalAlignment': 'CENTER'
        })
        
        # Largeur colonnes
        sheet_gmb.set_column_width(5, 5, 200)  # Titre
        sheet_gmb.set_column_width(6, 6, 400)  # Texte
        
        sheet_gmb.freeze(rows=1)
        
        logger.info("✅ Sheet 'Posts GMB' configurée")
        
        # ==========================================
        # SHEET 4: KPIs Hebdomadaires
        # ==========================================
        logger.info("\n🎯 Configuration Sheet 4: KPIs Hebdo")
        
        sheet_kpi = spreadsheet.add_worksheet('🎯 KPIs Hebdo', rows=100, cols=8)
        
        headers_kpi = [
            'Semaine', 'Leads Total', 'Leads Chauds',
            'Taux Conv. Lead→Contact (%)', 'Taux Conv. Contact→Résa (%)',
            'Réservations', 'CA (€)', 'ROI (%)'
        ]
        sheet_kpi.append_row(headers_kpi)
        
        sheet_kpi.format('A1:H1', {
            'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.8},
            'textFormat': {
                'bold': True,
                'foregroundColor': {'red': 1, 'green': 1, 'blue': 1},
                'fontSize': 11
            },
            'horizontalAlignment': 'CENTER'
        })
        
        sheet_kpi.freeze(rows=1)
        
        logger.info("✅ Sheet 'KPIs Hebdo' configurée")
        
        # ==========================================
        # SHEET 5: Templates Réponses
        # ==========================================
        logger.info("\n💬 Configuration Sheet 5: Templates")
        
        sheet_templates = spreadsheet.add_worksheet('💬 Templates', rows=50, cols=5)
        
        headers_templates = ['Type', 'Déclencheur', 'Template', 'Variables', 'Notes']
        sheet_templates.append_row(headers_templates)
        
        # Formatage
        sheet_templates.format('A1:E1', {
            'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.8},
            'textFormat': {
                'bold': True,
                'foregroundColor': {'red': 1, 'green': 1, 'blue': 1},
                'fontSize': 11
            },
            'horizontalAlignment': 'CENTER'
        })
        
        # Ajouter templates par défaut
        templates_data = [
            [
                'Forum - Lead Chaud',
                'Score > 120',
                'Bonjour {prenom},\n\nJe vois que vous cherchez {besoin} pour votre {evenement}. '
                'Je propose des photobooths premium en Île-de-France.\n\n'
                'Notre formule inclut:\n• Photos illimitées\n• Impressions instantanées\n'
                '• Accessoires et props\n• Livre d\'or digital\n\n'
                'Disponible pour {date} !\n\n'
                'Vous pouvez voir nos réalisations: photobooth-92.fr\n\nBelle journée ! 😊',
                '{prenom}, {besoin}, {evenement}, {date}',
                'Personnaliser selon le contexte'
            ],
            [
                'Forum - Lead Moyen',
                'Score 60-119',
                'Bonjour,\n\nJe propose des photobooths pour événements en Île-de-France. '
                'Si vous cherchez une animation originale, n\'hésitez pas à me contacter !\n\n'
                'Plus d\'infos: photobooth-92.fr\n\nCordialement',
                '',
                'Approche plus soft'
            ],
            [
                'Avis GMB - Positif',
                'Rating ≥ 4',
                'Merci infiniment {prenom} pour cet avis ! 🌟 '
                'C\'est un plaisir d\'avoir contribué au succès de votre événement. '
                'Au plaisir de vous revoir ! 📸',
                '{prenom}',
                'Réponse rapide (< 24h)'
            ],
            [
                'Avis GMB - Négatif',
                'Rating < 4',
                'Merci {prenom} pour votre retour. Nous prenons vos remarques très au sérieux '
                'et travaillons constamment à améliorer nos services. '
                'N\'hésitez pas à nous contacter directement pour en discuter. 📞',
                '{prenom}',
                'Réponse immédiate + call'
            ],
            [
                'Email B2B - Wedding Planner',
                'Prospect B2B',
                'Bonjour {prenom},\n\nJe suis Omar, gérant de Photobooth-92. '
                'Je propose des photobooths haut de gamme pour les mariages en Île-de-France.\n\n'
                'Je travaille avec plusieurs wedding planners et souhaite vous proposer '
                'une collaboration avec commission attractive (15%).\n\n'
                'Seriez-vous disponible pour échanger ?\n\nCordialement',
                '{prenom}, {entreprise}',
                'Followup à J+3 et J+7'
            ],
            [
                'Email B2B - Lieu de Réception',
                'Prospect B2B',
                'Bonjour,\n\nJe suis Omar de Photobooth-92. Nous proposons des photobooths '
                'premium pour événements.\n\nNous aimerions figurer dans vos recommandations '
                'de prestataires. En échange, nous pouvons vous offrir une commission ou '
                'une prestation gratuite pour vos propres événements.\n\nIntéressé(e) ?',
                '{nom_lieu}',
                'Proposition partenariat gagnant-gagnant'
            ]
        ]
        
        for row in templates_data:
            sheet_templates.append_row(row)
        
        # Largeur colonnes
        sheet_templates.set_column_width(3, 3, 500)  # Template
        
        sheet_templates.freeze(rows=1)
        
        logger.info("✅ Sheet 'Templates' configurée")
        
        # ==========================================
        # SHEET 6: Suivi Concurrence
        # ==========================================
        logger.info("\n👁️ Configuration Sheet 6: Concurrence")
        
        sheet_concur = spreadsheet.add_worksheet('👁️ Concurrence', rows=50, cols=8)
        
        headers_concur = [
            'Concurrent', 'URL GMB', 'Note Moyenne', 'Nb Avis',
            'Prix Estimé', 'Points Forts', 'Points Faibles', 'Actions'
        ]
        sheet_concur.append_row(headers_concur)
        
        sheet_concur.format('A1:H1', {
            'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.8},
            'textFormat': {
                'bold': True,
                'foregroundColor': {'red': 1, 'green': 1, 'blue': 1},
                'fontSize': 11
            },
            'horizontalAlignment': 'CENTER'
        })
        
        sheet_concur.freeze(rows=1)
        
        logger.info("✅ Sheet 'Concurrence' configurée")
        
        # ==========================================
        # Résumé
        # ==========================================
        logger.info("\n" + "=" * 60)
        logger.info("✅ DASHBOARD CRÉÉ AVEC SUCCÈS!")
        logger.info("=" * 60)
        logger.info(f"\n🔗 URL: {spreadsheet.url}")
        logger.info("\n📋 Sheets créées:")
        logger.info("   1. 📊 Leads")
        logger.info("   2. 📈 Stats Quotidiennes")
        logger.info("   3. 📝 Posts GMB")
        logger.info("   4. 🎯 KPIs Hebdo")
        logger.info("   5. 💬 Templates")
        logger.info("   6. 👁️ Concurrence")
        logger.info("\n⚡ Prochaines étapes:")
        logger.info("   1. Mettre à jour .env avec ton email")
        logger.info("   2. Lancer le scraper: python scripts/scraper_forums.py")
        logger.info("   3. Générer posts GMB: python scripts/gmb_automation.py")
        logger.info("   4. Suivre les résultats dans le dashboard!")
        logger.info("=" * 60)
        
        return spreadsheet.url
        
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    url = setup_dashboard()
    
    if url:
        print(f"\n🎉 Dashboard créé: {url}")
        print("\nSauvegarde cette URL dans ton .env:")
        print(f"GOOGLE_SHEET_URL={url}")
    else:
        print("\n❌ Échec de la création du dashboard")
