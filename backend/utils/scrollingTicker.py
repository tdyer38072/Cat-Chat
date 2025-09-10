"""
CAT CHAT Main Screen Scrolling Ticker System
Displays personalized promotional offers in a scrolling banner
Updates via web API when users log in
"""

import json
import random
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import requests

logger = logging.getLogger(__name__)

class ScrollingTickerSystem:
    """Scrolling promotional ticker for CAT CHAT main screen"""
    
    def __init__(self):
        self.ticker_api_url = "https://api.catchat.com/promos"
        self.local_offers = self._load_default_offers()
        self.ticker_speed = 50  # pixels per second
        self.max_ticker_items = 5  # Show 5 offers at once
        
    def _load_default_offers(self) -> List[Dict[str, Any]]:
        """Load default ticker offers (fallback if API fails)"""
        return [
            {
                'id': 'canva_inferno_pro',
                'text': '🔥 CanvaInferno Pro - Build $1000+ monthly template empires - $149.99 lifetime',
                'link': '/upgrade/canvainferno-pro',
                'priority': 10,
                'category': 'firelane'
            },
            {
                'id': 'free_lite_versions',
                'text': '✨ Try FREE Lite versions of all FireLanes - No credit card required',
                'link': '/firelanes/lite',
                'priority': 9,
                'category': 'free'
            },
            {
                'id': 'affiliate_sparkle',
                'text': '🛒 AffiliateSparkle - Legal affiliate data automation - $49.99 lifetime',
                'link': '/firelanes/affiliate-sparkle',
                'priority': 8,
                'category': 'firelane'
            },
            {
                'id': 'molten_macro',
                'text': '🎬 MoltenMacro - Excel-style automation for any app - $29.99 lifetime',
                'link': '/firelanes/molten-macro',
                'priority': 7,
                'category': 'firelane'
            },
            {
                'id': 'google_workspace',
                'text': '🚀 Google Workspace Business required for advanced automation - 14-day free trial',
                'link': 'https://workspace.google.com/partner/catchat',
                'priority': 6,
                'category': 'affiliate'
            },
            {
                'id': 'no_monthly_fees',
                'text': '💰 No monthly fees EVER - One-time purchases only - No hidden surprises!',
                'link': '/pricing',
                'priority': 9,
                'category': 'trust'
            },
            {
                'id': 'agency_bundle',
                'text': '🏢 Agency Bundle - All FireLanes + Google Workspace setup - $497 (Save $200)',
                'link': '/bundles/agency',
                'priority': 8,
                'category': 'bundle'
            }
        ]
    
    def get_ticker_content(self, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get ticker content for main screen"""
        
        try:
            # Try to fetch personalized offers from API
            if user_id:
                response = requests.get(f"{self.ticker_api_url}/personalized/{user_id}", timeout=3)
                if response.status_code == 200:
                    return response.json()['ticker_items']
        except:
            pass  # Fall back to local offers
        
        # Use local offers with basic personalization
        offers = self.local_offers.copy()
        
        # Add some variety - shuffle and pick top 5
        random.shuffle(offers)
        selected_offers = sorted(offers[:self.max_ticker_items], 
                               key=lambda x: x['priority'], reverse=True)
        
        return selected_offers
    
    def format_ticker_for_display(self, ticker_items: List[Dict[str, Any]]) -> str:
        """Format ticker items for scrolling display"""
        
        ticker_texts = []
        for item in ticker_items:
            ticker_texts.append(item['text'])
        
        # Join with separators for continuous scrolling
        return " • ".join(ticker_texts) + " • "
    
    def get_ticker_config(self) -> Dict[str, Any]:
        """Get ticker display configuration"""
        return {
            'speed': self.ticker_speed,
            'direction': 'left',  # Scroll left to right
            'pause_on_hover': True,
            'auto_update_interval': 300,  # 5 minutes
            'style': {
                'background': 'linear-gradient(90deg, #FF6B35, #F59E0B)',
                'color': 'white',
                'font_weight': 'bold',
                'padding': '8px 0',
                'font_size': '14px'
            }
        }
    
    def update_offers_from_web(self) -> bool:
        """Update offers from web API"""
        try:
            response = requests.get(f"{self.ticker_api_url}/latest", timeout=5)
            if response.status_code == 200:
                data = response.json()
                self.local_offers = data.get('offers', self.local_offers)
                logger.info("Updated ticker offers from web API")
                return True
        except Exception as e:
            logger.warning(f"Failed to update offers from web: {e}")
        
        return False
    
    def get_emergency_ticker(self) -> str:
        """Get emergency/maintenance ticker message"""
        return "🔧 CAT CHAT is updating to serve you better - All systems operational • 💎 No monthly fees EVER • 🔥 New FireLanes coming soon"

class TickerComponent:
    """Frontend ticker component configuration"""
    
    @staticmethod
    def get_react_config() -> Dict[str, Any]:
        """Get React component configuration for ticker"""
        return {
            'component': 'ScrollingTicker',
            'props': {
                'className': 'catchat-ticker',
                'speed': 50,
                'pauseOnHover': True,
                'gradient': True,
                'autoUpdate': True,
                'updateInterval': 300000,  # 5 minutes in ms
                'apiEndpoint': '/api/ticker/content',
                'fallbackContent': '🔥 Welcome to CAT CHAT - No monthly fees, pure automation power!'
            },
            'style': {
                'position': 'fixed',
                'top': '0',
                'left': '0',
                'right': '0',
                'zIndex': '1000',
                'background': 'linear-gradient(90deg, #FF6B35, #F59E0B)',
                'color': 'white',
                'padding': '8px 0',
                'fontWeight': 'bold',
                'fontSize': '14px',
                'whiteSpace': 'nowrap',
                'overflow': 'hidden'
            }
        }

# Example ticker content variations
TICKER_VARIATIONS = {
    'new_user': [
        "🎉 Welcome to CAT CHAT! Try our FREE Lite FireLanes - No credit card required",
        "✨ Start with CanvaInferno Lite - Create 10 Instagram posts automatically (FREE)",
        "🚀 One-time purchases only - No monthly subscription traps!"
    ],
    'lite_user': [
        "💎 Ready to upgrade? CanvaInferno Pro unlocks unlimited designs + $1000+ monthly potential",
        "🔥 You love Lite? Unlock ALL platforms with Pro version - $149.99 lifetime",
        "📈 Template empire awaits - Upgrade to Pro for resale rights"
    ],
    'pro_user': [
        "🏢 Try our Agency Bundle - All FireLanes + advanced features - Save $200",
        "🛒 AffiliateSparkle perfect for your marketing automation needs",
        "🎬 MoltenMacro complements your workflow automation perfectly"
    ],
    'agency': [
        "🚀 Google Workspace Business required for advanced team automation",
        "💼 Agency Bundle includes priority support + team collaboration features", 
        "📊 Bulk licensing available for teams - Contact us for rates"
    ]
}

def get_ticker_system():
    """Get ticker system instance"""
    return ScrollingTickerSystem()

# Export for frontend integration
__all__ = ['ScrollingTickerSystem', 'TickerComponent', 'get_ticker_system', 'TICKER_VARIATIONS']
