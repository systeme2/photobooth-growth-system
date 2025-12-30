#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Instagram Automation - Growth Hacking
Auto-like, follow, comment pour croissance organique
"""

import os
import time
import random
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict

# Imports
try:
    from playwright.sync_api import sync_playwright
    from dotenv import load_dotenv
    import json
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
        logging.FileHandler(BASE_DIR / 'logs' / 'instagram_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class InstagramBot:
    """Bot Instagram pour growth hacking"""
    
    def __init__(self):
        self.username = os.getenv('INSTAGRAM_USERNAME')
        self.password = os.getenv('INSTAGRAM_PASSWORD')
        self.business_name = os.getenv('BUSINESS_NAME', 'Photobooth-92')
        
        # Hashtags cibles
        self.target_hashtags = [
            'mariageparis',
            'mariagefrance',
            'mariageidf',
            'weddingparis',
            'photobooth',
            'photoboothfrance',
            'mariageiledefrance',
            'organisationmariage',
            'weddingplanner',
            'evenementparis'
        ]
        
        # Comptes cibles (wedding planners, lieux)
        self.target_accounts = [
            # À remplir avec des comptes pertinents
        ]
        
        # Comments templates
        self.comment_templates = [
            "Magnifique ! 😍",
            "Superbe ! ✨",
            "J'adore ! 💕",
            "Très beau ! 👏",
            "Top ! 🔥",
            "Incroyable ! 🤩",
            "Splendide ! ⭐",
            "Sublime ! 💫"
        ]
        
        # Statistiques
        self.stats = {
            'likes': 0,
            'follows': 0,
            'comments': 0,
            'unfollows': 0
        }
        
        # Limites journalières (pour éviter shadowban)
        self.daily_limits = {
            'likes': int(os.getenv('IG_DAILY_LIKES', 150)),
            'follows': int(os.getenv('IG_DAILY_FOLLOWS', 50)),
            'comments': int(os.getenv('IG_DAILY_COMMENTS', 30)),
            'unfollows': int(os.getenv('IG_DAILY_UNFOLLOWS', 50))
        }
        
        logger.info("📸 InstagramBot initialisé")
    
    def login(self, page):
        """Connexion à Instagram"""
        logger.info("🔐 Connexion à Instagram...")
        
        try:
            page.goto('https://www.instagram.com/', timeout=30000)
            time.sleep(3)
            
            # Accepter cookies si présent
            try:
                accept_btn = page.query_selector('button:has-text("Tout accepter")')
                if accept_btn:
                    accept_btn.click()
                    time.sleep(1)
            except:
                pass
            
            # Remplir username
            page.fill('input[name="username"]', self.username)
            time.sleep(0.5)
            
            # Remplir password
            page.fill('input[name="password"]', self.password)
            time.sleep(0.5)
            
            # Cliquer sur login
            page.click('button[type="submit"]')
            time.sleep(5)
            
            # Refuser "Enregistrer les infos"
            try:
                not_now = page.query_selector('button:has-text("Plus tard")')
                if not_now:
                    not_now.click()
                    time.sleep(2)
            except:
                pass
            
            # Refuser notifications
            try:
                not_now = page.query_selector('button:has-text("Plus tard")')
                if not_now:
                    not_now.click()
                    time.sleep(2)
            except:
                pass
            
            logger.info("✅ Connexion réussie")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur connexion: {e}")
            return False
    
    def like_posts_by_hashtag(self, page, hashtag: str, max_likes: int = 20):
        """Liker des posts d'un hashtag"""
        logger.info(f"❤️ Like posts #{hashtag} (max: {max_likes})")
        
        try:
            # Aller sur le hashtag
            url = f"https://www.instagram.com/explore/tags/{hashtag}/"
            page.goto(url, timeout=30000)
            time.sleep(3)
            
            # Cliquer sur premier post
            first_post = page.query_selector('article a')
            if not first_post:
                logger.warning("  ⚠️ Aucun post trouvé")
                return
            
            first_post.click()
            time.sleep(2)
            
            likes_done = 0
            
            while likes_done < max_likes:
                try:
                    # Vérifier si déjà liké
                    like_btn = page.query_selector('svg[aria-label="J\'aime"]')
                    
                    if like_btn:
                        # Liker
                        like_btn.click()
                        likes_done += 1
                        self.stats['likes'] += 1
                        
                        logger.info(f"  ❤️ [{likes_done}/{max_likes}] Liké")
                        
                        # Pause aléatoire (humain-like)
                        time.sleep(random.uniform(2, 5))
                    else:
                        logger.debug("  ⚠️ Déjà liké ou like_btn non trouvé")
                    
                    # Aller au post suivant
                    next_btn = page.query_selector('a:has-text("Suivant")')
                    if not next_btn:
                        next_btn = page.query_selector('svg[aria-label="Suivant"]')
                    
                    if next_btn:
                        next_btn.click()
                        time.sleep(random.uniform(2, 4))
                    else:
                        logger.warning("  ⚠️ Bouton suivant non trouvé")
                        break
                
                except Exception as e:
                    logger.error(f"  ❌ Erreur like: {e}")
                    break
            
            logger.info(f"✅ {likes_done} posts likés sur #{hashtag}")
            
        except Exception as e:
            logger.error(f"❌ Erreur hashtag {hashtag}: {e}")
    
    def follow_users_from_hashtag(self, page, hashtag: str, max_follows: int = 10):
        """Follow des utilisateurs d'un hashtag"""
        logger.info(f"👥 Follow users #{hashtag} (max: {max_follows})")
        
        try:
            url = f"https://www.instagram.com/explore/tags/{hashtag}/"
            page.goto(url, timeout=30000)
            time.sleep(3)
            
            # Cliquer sur premier post
            first_post = page.query_selector('article a')
            if not first_post:
                return
            
            first_post.click()
            time.sleep(2)
            
            follows_done = 0
            
            while follows_done < max_follows:
                try:
                    # Chercher bouton Follow
                    follow_btn = page.query_selector('button:has-text("Suivre")')
                    
                    if follow_btn:
                        follow_btn.click()
                        follows_done += 1
                        self.stats['follows'] += 1
                        
                        logger.info(f"  👥 [{follows_done}/{max_follows}] Suivi")
                        
                        time.sleep(random.uniform(3, 6))
                    
                    # Post suivant
                    next_btn = page.query_selector('svg[aria-label="Suivant"]')
                    if next_btn:
                        next_btn.click()
                        time.sleep(random.uniform(2, 4))
                    else:
                        break
                
                except Exception as e:
                    logger.error(f"  ❌ Erreur follow: {e}")
                    break
            
            logger.info(f"✅ {follows_done} users suivis sur #{hashtag}")
            
        except Exception as e:
            logger.error(f"❌ Erreur: {e}")
    
    def comment_on_posts(self, page, hashtag: str, max_comments: int = 5):
        """Commenter des posts"""
        logger.info(f"💬 Comment posts #{hashtag} (max: {max_comments})")
        
        try:
            url = f"https://www.instagram.com/explore/tags/{hashtag}/"
            page.goto(url, timeout=30000)
            time.sleep(3)
            
            first_post = page.query_selector('article a')
            if not first_post:
                return
            
            first_post.click()
            time.sleep(2)
            
            comments_done = 0
            
            while comments_done < max_comments:
                try:
                    # Cliquer sur zone commentaire
                    comment_area = page.query_selector('textarea[aria-label="Ajouter un commentaire..."]')
                    
                    if comment_area:
                        comment_area.click()
                        time.sleep(1)
                        
                        # Choisir un commentaire aléatoire
                        comment = random.choice(self.comment_templates)
                        
                        # Écrire
                        comment_area.fill(comment)
                        time.sleep(1)
                        
                        # Envoyer
                        post_btn = page.query_selector('button:has-text("Publier")')
                        if post_btn:
                            post_btn.click()
                            comments_done += 1
                            self.stats['comments'] += 1
                            
                            logger.info(f"  💬 [{comments_done}/{max_comments}] Commenté: {comment}")
                            
                            time.sleep(random.uniform(5, 10))
                    
                    # Post suivant
                    next_btn = page.query_selector('svg[aria-label="Suivant"]')
                    if next_btn:
                        next_btn.click()
                        time.sleep(random.uniform(3, 5))
                    else:
                        break
                
                except Exception as e:
                    logger.error(f"  ❌ Erreur comment: {e}")
                    break
            
            logger.info(f"✅ {comments_done} commentaires postés")
            
        except Exception as e:
            logger.error(f"❌ Erreur: {e}")
    
    def unfollow_non_followers(self, page, max_unfollows: int = 20):
        """Unfollow ceux qui ne follow pas back"""
        logger.info(f"👋 Unfollow non-followers (max: {max_unfollows})")
        
        try:
            # Aller sur profil
            page.goto(f'https://www.instagram.com/{self.username}/', timeout=30000)
            time.sleep(3)
            
            # Cliquer sur "abonnements"
            following_link = page.query_selector('a[href*="/following/"]')
            if not following_link:
                logger.warning("  ⚠️ Lien abonnements non trouvé")
                return
            
            following_link.click()
            time.sleep(3)
            
            # Scroll pour charger
            dialog = page.query_selector('div[role="dialog"]')
            if not dialog:
                return
            
            for _ in range(3):
                page.evaluate('arguments[0].scrollTop = arguments[0].scrollHeight', dialog)
                time.sleep(2)
            
            # Récupérer liste utilisateurs
            users = dialog.query_selector_all('button:has-text("Suivi(e)")')
            
            unfollows_done = 0
            
            for user_btn in users[:max_unfollows]:
                try:
                    user_btn.click()
                    time.sleep(1)
                    
                    # Confirmer unfollow
                    confirm_btn = page.query_selector('button:has-text("Ne plus suivre")')
                    if confirm_btn:
                        confirm_btn.click()
                        unfollows_done += 1
                        self.stats['unfollows'] += 1
                        
                        logger.info(f"  👋 [{unfollows_done}/{max_unfollows}] Unfollow")
                        
                        time.sleep(random.uniform(3, 6))
                
                except Exception as e:
                    logger.error(f"  ❌ Erreur unfollow: {e}")
                    continue
            
            logger.info(f"✅ {unfollows_done} unfollows effectués")
            
        except Exception as e:
            logger.error(f"❌ Erreur: {e}")
    
    def save_stats(self):
        """Sauvegarder les statistiques"""
        stats_file = BASE_DIR / 'data' / 'instagram_stats.json'
        
        # Charger stats existantes
        all_stats = []
        if stats_file.exists():
            with open(stats_file, 'r') as f:
                all_stats = json.load(f)
        
        # Ajouter stats du jour
        today_stats = {
            'date': datetime.now().isoformat(),
            **self.stats
        }
        all_stats.append(today_stats)
        
        # Sauvegarder
        with open(stats_file, 'w') as f:
            json.dump(all_stats, f, indent=2)
        
        logger.info(f"💾 Stats sauvegardées: {self.stats}")
    
    def run_growth_cycle(self):
        """Exécuter un cycle de growth complet"""
        logger.info("=" * 60)
        logger.info("📸 INSTAGRAM GROWTH CYCLE")
        logger.info("=" * 60)
        
        if not self.username or not self.password:
            logger.error("❌ INSTAGRAM_USERNAME et INSTAGRAM_PASSWORD requis")
            return
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(
                user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15'
            )
            page = context.new_page()
            
            # Connexion
            if not self.login(page):
                browser.close()
                return
            
            # Sélectionner hashtags aléatoires
            selected_hashtags = random.sample(
                self.target_hashtags,
                min(3, len(self.target_hashtags))
            )
            
            logger.info(f"\n🎯 Hashtags sélectionnés: {selected_hashtags}")
            
            # Cycle d'actions
            for hashtag in selected_hashtags:
                logger.info(f"\n{'='*50}")
                logger.info(f"Hashtag: #{hashtag}")
                
                # Likes
                remaining_likes = self.daily_limits['likes'] - self.stats['likes']
                if remaining_likes > 0:
                    self.like_posts_by_hashtag(
                        page,
                        hashtag,
                        max_likes=min(20, remaining_likes)
                    )
                
                time.sleep(random.uniform(10, 20))
                
                # Follows
                remaining_follows = self.daily_limits['follows'] - self.stats['follows']
                if remaining_follows > 0:
                    self.follow_users_from_hashtag(
                        page,
                        hashtag,
                        max_follows=min(10, remaining_follows)
                    )
                
                time.sleep(random.uniform(10, 20))
                
                # Comments (moins fréquents)
                remaining_comments = self.daily_limits['comments'] - self.stats['comments']
                if remaining_comments > 0 and random.random() < 0.5:
                    self.comment_on_posts(
                        page,
                        hashtag,
                        max_comments=min(5, remaining_comments)
                    )
                
                time.sleep(random.uniform(15, 30))
            
            # Unfollows (à la fin)
            remaining_unfollows = self.daily_limits['unfollows'] - self.stats['unfollows']
            if remaining_unfollows > 0:
                logger.info(f"\n{'='*50}")
                self.unfollow_non_followers(page, max_unfollows=20)
            
            browser.close()
        
        # Sauvegarde stats
        self.save_stats()
        
        logger.info("\n" + "=" * 60)
        logger.info("✅ CYCLE TERMINÉ")
        logger.info(f"📊 Statistiques:")
        logger.info(f"   Likes: {self.stats['likes']}")
        logger.info(f"   Follows: {self.stats['follows']}")
        logger.info(f"   Comments: {self.stats['comments']}")
        logger.info(f"   Unfollows: {self.stats['unfollows']}")
        logger.info("=" * 60)


if __name__ == "__main__":
    bot = InstagramBot()
    bot.run_growth_cycle()
