#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
API REST Server - FastAPI
Communication WordPress ↔ VPS Python
"""

import os
import json
import secrets
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict
import hashlib

# Imports
try:
    from fastapi import FastAPI, HTTPException, Depends, Header, status
    from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import BaseModel
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
    from dotenv import load_dotenv
    import uvicorn
except ImportError as e:
    print(f"❌ Erreur import: {e}")
    print("Installer: pip install fastapi uvicorn pydantic")
    exit(1)

# Configuration
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

# FastAPI app
app = FastAPI(
    title="Photobooth Growth API",
    description="API REST pour système Growth Hacking",
    version="1.0.0"
)

# CORS pour WordPress
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv('WORDPRESS_URL', '*')  # URL de ton WordPress
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sécurité
security = HTTPBearer()
API_KEYS = os.getenv('API_KEYS', '').split(',')  # Clés API autorisées

# Models Pydantic
class Lead(BaseModel):
    source: str
    title: str
    content: str
    score: int
    url: str
    author: Optional[str] = None
    date_posted: Optional[str] = None

class StatsResponse(BaseModel):
    total_leads: int
    hot_leads: int
    avg_score: float
    today_leads: int
    week_leads: int
    month_leads: int

class ScrapingStatus(BaseModel):
    last_run: str
    next_run: str
    status: str
    leads_found: int

# Authentification
def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Vérifier la clé API"""
    token = credentials.credentials
    
    if token not in API_KEYS or not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clé API invalide"
        )
    
    return token

# Routes

@app.get("/")
async def root():
    """Route racine"""
    return {
        "name": "Photobooth Growth API",
        "version": "1.0.0",
        "status": "online"
    }

@app.get("/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/leads", response_model=List[Lead])
async def get_leads(
    limit: int = 50,
    min_score: int = 0,
    source: Optional[str] = None,
    api_key: str = Depends(verify_api_key)
):
    """Récupérer les leads depuis Google Sheets"""
    
    try:
        # Connexion Google Sheets
        creds_path = BASE_DIR / 'credentials' / 'google_credentials.json'
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        creds = ServiceAccountCredentials.from_json_keyfile_name(str(creds_path), scope)
        client = gspread.authorize(creds)
        
        sheet_name = os.getenv('GOOGLE_SHEET_NAME', 'Photobooth_Leads')
        spreadsheet = client.open(sheet_name)
        sheet = spreadsheet.worksheet('📊 Leads')
        
        # Récupérer toutes les données
        data = sheet.get_all_records()
        
        # Filtrer
        leads = []
        for row in data:
            if row.get('Score', 0) >= min_score:
                if source and row.get('Source') != source:
                    continue
                
                lead = Lead(
                    source=row.get('Source', ''),
                    title=row.get('Titre', ''),
                    content=row.get('Contenu', ''),
                    score=row.get('Score', 0),
                    url=row.get('URL', ''),
                    author=row.get('Auteur'),
                    date_posted=row.get('Date Post')
                )
                leads.append(lead)
        
        # Trier par score décroissant
        leads.sort(key=lambda x: x.score, reverse=True)
        
        return leads[:limit]
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur récupération leads: {str(e)}"
        )

@app.get("/api/stats", response_model=StatsResponse)
async def get_stats(api_key: str = Depends(verify_api_key)):
    """Récupérer les statistiques globales"""
    
    try:
        creds_path = BASE_DIR / 'credentials' / 'google_credentials.json'
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        creds = ServiceAccountCredentials.from_json_keyfile_name(str(creds_path), scope)
        client = gspread.authorize(creds)
        
        sheet_name = os.getenv('GOOGLE_SHEET_NAME', 'Photobooth_Leads')
        spreadsheet = client.open(sheet_name)
        sheet = spreadsheet.worksheet('📊 Leads')
        
        data = sheet.get_all_records()
        
        # Calculs
        total_leads = len(data)
        hot_leads = len([r for r in data if r.get('Score', 0) >= 120])
        avg_score = sum(r.get('Score', 0) for r in data) / total_leads if total_leads > 0 else 0
        
        # Leads aujourd'hui
        today = datetime.now().strftime('%Y-%m-%d')
        today_leads = len([r for r in data if r.get('Date Scraping', '').startswith(today)])
        
        # Leads cette semaine
        week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        week_leads = len([r for r in data if r.get('Date Scraping', '') >= week_ago])
        
        # Leads ce mois
        month_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        month_leads = len([r for r in data if r.get('Date Scraping', '') >= month_ago])
        
        return StatsResponse(
            total_leads=total_leads,
            hot_leads=hot_leads,
            avg_score=round(avg_score, 1),
            today_leads=today_leads,
            week_leads=week_leads,
            month_leads=month_leads
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur récupération stats: {str(e)}"
        )

@app.get("/api/scraping/status", response_model=ScrapingStatus)
async def get_scraping_status(api_key: str = Depends(verify_api_key)):
    """Statut du scraping"""
    
    try:
        # Lire le fichier de status
        status_file = BASE_DIR / 'data' / 'scraping_status.json'
        
        if status_file.exists():
            with open(status_file, 'r') as f:
                status_data = json.load(f)
        else:
            status_data = {
                'last_run': 'Jamais',
                'next_run': 'Bientôt',
                'status': 'En attente',
                'leads_found': 0
            }
        
        return ScrapingStatus(**status_data)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur statut scraping: {str(e)}"
        )

@app.post("/api/scraping/trigger")
async def trigger_scraping(api_key: str = Depends(verify_api_key)):
    """Déclencher un scraping manuel"""
    
    try:
        import subprocess
        
        # Lancer le scraper en background
        result = subprocess.Popen(
            ['python', 'scripts/scraper_forums.py'],
            cwd=str(BASE_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        return {
            "status": "Scraping démarré",
            "pid": result.pid,
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur déclenchement scraping: {str(e)}"
        )

@app.post("/api/gmb/generate")
async def generate_gmb_posts(
    num_posts: int = 6,
    api_key: str = Depends(verify_api_key)
):
    """Générer des posts GMB"""
    
    try:
        import subprocess
        
        result = subprocess.Popen(
            ['python', 'scripts/gmb_automation.py'],
            cwd=str(BASE_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        return {
            "status": "Posts GMB en cours de génération",
            "num_posts": num_posts,
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur génération GMB: {str(e)}"
        )

@app.get("/api/config")
async def get_config(api_key: str = Depends(verify_api_key)):
    """Récupérer la configuration actuelle (sans secrets)"""
    
    return {
        "business_name": os.getenv('BUSINESS_NAME'),
        "business_website": os.getenv('BUSINESS_WEBSITE'),
        "min_lead_score": os.getenv('MIN_LEAD_SCORE'),
        "hot_lead_score": os.getenv('HOT_LEAD_SCORE'),
        "scraping_interval": os.getenv('SCRAPING_INTERVAL_MINUTES'),
        "target_locations": os.getenv('TARGET_LOCATIONS', '').split(',')
    }

@app.post("/api/config/update")
async def update_config(
    config: Dict,
    api_key: str = Depends(verify_api_key)
):
    """Mettre à jour la configuration"""
    
    try:
        env_file = BASE_DIR / '.env'
        
        # Lire .env actuel
        if env_file.exists():
            with open(env_file, 'r') as f:
                lines = f.readlines()
        else:
            lines = []
        
        # Mettre à jour les valeurs
        updated_lines = []
        updated_keys = set()
        
        for line in lines:
            if '=' in line and not line.strip().startswith('#'):
                key = line.split('=')[0].strip()
                
                if key in config:
                    updated_lines.append(f"{key}={config[key]}\n")
                    updated_keys.add(key)
                else:
                    updated_lines.append(line)
            else:
                updated_lines.append(line)
        
        # Ajouter nouvelles clés
        for key, value in config.items():
            if key not in updated_keys:
                updated_lines.append(f"{key}={value}\n")
        
        # Écrire .env
        with open(env_file, 'w') as f:
            f.writelines(updated_lines)
        
        return {
            "status": "Configuration mise à jour",
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur mise à jour config: {str(e)}"
        )

# Lancement serveur
if __name__ == "__main__":
    port = int(os.getenv('API_PORT', 8000))
    
    print("=" * 60)
    print("🚀 API Server - Photobooth Growth System")
    print("=" * 60)
    print(f"Port: {port}")
    print(f"URL: http://localhost:{port}")
    print(f"Docs: http://localhost:{port}/docs")
    print("=" * 60)
    
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
