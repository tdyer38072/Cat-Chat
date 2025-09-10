#!/usr/bin/env python3
"""
Bundle Access Checker
Simple utility to check if users have purchased plugin bundles
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, bool

logger = logging.getLogger(__name__)

class BundleAccessChecker:
    """Check user access to plugin bundles"""
    
    def __init__(self):
        self.bundle_config = self._load_bundle_config()
        self.user_purchases = self._load_user_purchases()
    
    def _load_bundle_config(self) -> Dict:
        """Load bundle configuration"""
        try:
            config_path = Path('plugin_bundles.json')
            if config_path.exists():
                with open(config_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load bundle config: {e}")
        
        return {"bundles": {}}
    
    def _load_user_purchases(self) -> Dict:
        """Load user purchase records"""
        try:
            purchases_path = Path('data/user_purchases.json')
            if purchases_path.exists():
                with open(purchases_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"No user purchases file found: {e}")
        
        return {}
    
    def check_user_bundle_access(self, user_id: str, bundle_name: str) -> bool:
        """Check if user has access to specific bundle"""
        try:
            # For development: allow access if no purchase system yet
            if not self.user_purchases:
                logger.info(f"No purchase system - allowing {bundle_name} access for {user_id}")
                return True
            
            user_bundles = self.user_purchases.get(user_id, {}).get('bundles', [])
            return bundle_name in user_bundles
            
        except Exception as e:
            logger.error(f"Bundle access check error: {e}")
            return False
    
    def record_bundle_purchase(self, user_id: str, bundle_name: str, price: float) -> bool:
        """Record a bundle purchase"""
        try:
            if user_id not in self.user_purchases:
                self.user_purchases[user_id] = {
                    'bundles': [],
                    'purchases': [],
                    'total_spent': 0.0
                }
            
            # Add bundle to user's account
            if bundle_name not in self.user_purchases[user_id]['bundles']:
                self.user_purchases[user_id]['bundles'].append(bundle_name)
                
                # Record purchase details
                purchase_record = {
                    'bundle': bundle_name,
                    'price': price,
                    'timestamp': __import__('time').time(),
                    'status': 'completed'
                }
                
                self.user_purchases[user_id]['purchases'].append(purchase_record)
                self.user_purchases[user_id]['total_spent'] += price
                
                # Save to file
                self._save_user_purchases()
                
                logger.info(f"Recorded bundle purchase: {user_id} bought {bundle_name} for ${price}")
                return True
            
            return False  # Already purchased
            
        except Exception as e:
            logger.error(f"Failed to record purchase: {e}")
            return False
    
    def get_user_bundles(self, user_id: str) -> List[str]:
        """Get list of bundles user has purchased"""
        return self.user_purchases.get(user_id, {}).get('bundles', [])
    
    def get_available_bundles(self) -> Dict:
        """Get all available bundles"""
        return self.bundle_config.get('bundles', {})
    
    def _save_user_purchases(self):
        """Save user purchases to file"""
        try:
            purchases_path = Path('data/user_purchases.json')
            purchases_path.parent.mkdir(exist_ok=True)
            
            with open(purchases_path, 'w') as f:
                json.dump(self.user_purchases, f, indent=2)
                
        except Exception as e:
            logger.error(f"Failed to save user purchases: {e}")

# Global instance for easy import
_bundle_checker = None

def get_bundle_checker() -> BundleAccessChecker:
    """Get singleton bundle checker instance"""
    global _bundle_checker
    if _bundle_checker is None:
        _bundle_checker = BundleAccessChecker()
    return _bundle_checker

def check_user_bundle_access(user_id: str, bundle_name: str) -> bool:
    """Convenience function for checking bundle access"""
    checker = get_bundle_checker()
    return checker.check_user_bundle_access(user_id, bundle_name)

def record_bundle_purchase(user_id: str, bundle_name: str, price: float) -> bool:
    """Convenience function for recording purchases"""
    checker = get_bundle_checker()
    return checker.record_bundle_purchase(user_id, bundle_name, price)

# Export for easy importing
__all__ = ['BundleAccessChecker', 'check_user_bundle_access', 'record_bundle_purchase', 'get_bundle_checker']
