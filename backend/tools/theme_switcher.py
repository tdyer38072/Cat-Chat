#!/usr/bin/env python3
"""
CAT CHAT Theme Switcher CLI

Usage:
    python theme_switcher.py --theme firelane_core
    python theme_switcher.py --list
    python theme_switcher.py --random
    python theme_switcher.py --current
"""

import json
import argparse
import random
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

try:
    from utils.tier_utils import TierManager
except ImportError:
    print("Warning: Could not import TierManager. Tier checking disabled.")
    TierManager = None

class ThemeSwitcher:
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.themes_file = self.base_dir / "cat_chat_themes.json"
        self.settings_file = self.base_dir.parent / "frontend" / "cat_chat_settings.json"
        
        # Fallback settings file locations
        if not self.settings_file.exists():
            self.settings_file = self.base_dir / "cat_chat_settings.json"
        
        self.themes = self.load_themes()
        self.tier_manager = TierManager() if TierManager else None
        
    def load_themes(self):
        """Load themes from JSON file"""
        try:
            with open(self.themes_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('themes', [])
        except FileNotFoundError:
            print(f"Error: Themes file not found at {self.themes_file}")
            return []
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in themes file: {e}")
            return []
    
    def load_settings(self):
        """Load current settings"""
        try:
            with open(self.settings_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            # Create default settings
            default_settings = {
                "version": "1.12",
                "user_settings": {
                    "ACTIVE_THEME": "cozy_vibes",
                    "USER_TIER": "lite"
                }
            }
            return default_settings
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in settings file: {e}")
            return {"user_settings": {}}
    
    def save_settings(self, settings):
        """Save settings to file"""
        try:
            # Ensure directory exists
            self.settings_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
    def get_user_tier(self):
        """Get user tier from settings or tier manager"""
        if self.tier_manager:
            return self.tier_manager.user_tier
        
        settings = self.load_settings()
        return settings.get('user_settings', {}).get('USER_TIER', 'lite')
    
    def is_theme_unlocked(self, theme):
        """Check if theme is unlocked for current user tier"""
        if not self.tier_manager:
            # Fallback tier checking
            user_tier = self.get_user_tier()
            required_tier = theme.get('tier_required', 'lite')
            
            tier_ranks = {'lite': 0, 'pro': 1, 'agency': 2}
            user_rank = tier_ranks.get(user_tier, 0)
            required_rank = tier_ranks.get(required_tier, 0)
            
            return user_rank >= required_rank
        
        # Use tier manager if available
        required_tier = theme.get('tier_required', 'lite')
        user_tier = self.tier_manager.user_tier
        return self.tier_manager.tier_rank(user_tier) >= self.tier_manager.tier_rank(required_tier)
    
    def find_theme(self, theme_id):
        """Find theme by ID"""
        return next((theme for theme in self.themes if theme['id'] == theme_id), None)
    
    def list_themes(self):
        """List all available themes"""
        if not self.themes:
            print("No themes available.")
            return
        
        user_tier = self.get_user_tier()
        print(f"Available themes (User tier: {user_tier}):\n")
        
        for theme in self.themes:
            locked = "🔒" if not self.is_theme_unlocked(theme) else "✅"
            effects = ""
            if theme.get('effects'):
                effect_list = list(theme['effects'].keys())
                effects = f" (Effects: {', '.join(effect_list)})"
            
            print(f"{locked} {theme['id']:<20} - {theme['name']}")
            print(f"   Tier: {theme.get('tier_required', 'lite'):<8} Persona: {theme.get('default_persona', 'N/A')}")
            print(f"   {theme.get('description', 'No description')}{effects}")
            print()
    
    def get_current_theme(self):
        """Get currently active theme"""
        settings = self.load_settings()
        current_id = settings.get('user_settings', {}).get('ACTIVE_THEME', 'cozy_vibes')
        return self.find_theme(current_id), current_id
    
    def switch_theme(self, theme_id):
        """Switch to specified theme"""
        theme = self.find_theme(theme_id)
        
        if not theme:
            print(f"Error: Theme '{theme_id}' not found.")
            print("Use --list to see available themes.")
            return False
        
        if not self.is_theme_unlocked(theme):
            required_tier = theme.get('tier_required', 'lite')
            user_tier = self.get_user_tier()
            print(f"Error: Theme '{theme_id}' requires {required_tier} tier.")
            print(f"Your current tier: {user_tier}")
            print("Upgrade your account to unlock this theme.")
            return False
        
        # Load and update settings
        settings = self.load_settings()
        if 'user_settings' not in settings:
            settings['user_settings'] = {}
        
        settings['user_settings']['ACTIVE_THEME'] = theme_id
        
        if self.save_settings(settings):
            print(f"✅ Theme switched to '{theme['name']}' ({theme_id})")
            
            # Show theme info
            print(f"Description: {theme.get('description', 'No description')}")
            print(f"Default Persona: {theme.get('default_persona', 'N/A')}")
            print(f"CSS Class: {theme.get('css_class', 'N/A')}")
            
            if theme.get('effects'):
                print(f"Effects: {', '.join(theme['effects'].keys())}")
            
            # Emit theme change event (if running in GUI context)
            self.emit_theme_change(theme)
            
            return True
        else:
            print("Error: Failed to save theme setting.")
            return False
    
    def emit_theme_change(self, theme):
        """Emit theme change event for Electron/GUI reload"""
        try:
            # Create a simple signal file that the frontend can watch
            signal_file = self.base_dir.parent / ".theme_change_signal"
            with open(signal_file, 'w') as f:
                json.dump({
                    'theme_id': theme['id'],
                    'theme_name': theme['name'],
                    'timestamp': str(Path().resolve().stat().st_mtime)
                }, f)
        except Exception:
            pass  # Silent fail - GUI might not be running
    
    def random_theme(self):
        """Switch to a random unlocked theme"""
        unlocked_themes = [theme for theme in self.themes if self.is_theme_unlocked(theme)]
        
        if not unlocked_themes:
            print("No unlocked themes available.")
            return False
        
        # Exclude current theme from random selection
        current_theme, current_id = self.get_current_theme()
        available_themes = [theme for theme in unlocked_themes if theme['id'] != current_id]
        
        if not available_themes:
            print("No other themes available for random selection.")
            return False
        
        random_theme = random.choice(available_themes)
        print(f"🎲 Randomly selected: {random_theme['name']}")
        return self.switch_theme(random_theme['id'])

def main():
    parser = argparse.ArgumentParser(description='CAT CHAT Theme Switcher')
    parser.add_argument('--theme', '-t', help='Theme ID to switch to')
    parser.add_argument('--list', '-l', action='store_true', help='List all available themes')
    parser.add_argument('--current', '-c', action='store_true', help='Show current theme')
    parser.add_argument('--random', '-r', action='store_true', help='Switch to random theme')
    parser.add_argument('--tier', help='Override user tier for testing (lite/pro/agency)')
    
    args = parser.parse_args()
    
    switcher = ThemeSwitcher()
    
    # Override tier if specified (for testing)
    if args.tier:
        if hasattr(switcher.tier_manager, 'user_tier'):
            switcher.tier_manager.user_tier = args.tier
        else:
            settings = switcher.load_settings()
            settings.setdefault('user_settings', {})['USER_TIER'] = args.tier
            switcher.save_settings(settings)
    
    if args.list:
        switcher.list_themes()
    elif args.current:
        current_theme, theme_id = switcher.get_current_theme()
        if current_theme:
            print(f"Current theme: {current_theme['name']} ({theme_id})")
            print(f"Description: {current_theme.get('description', 'No description')}")
        else:
            print(f"Current theme ID: {theme_id} (not found in themes file)")
    elif args.random:
        switcher.random_theme()
    elif args.theme:
        switcher.switch_theme(args.theme)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
