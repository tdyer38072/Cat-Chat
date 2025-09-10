#!/usr/bin/env python3
"""
Advanced Plugin Categorization and Management System
Intelligent sorting, discovery, and orchestration of CAT CHAT plugins
Location: backend/plugin_management/advanced_plugin_manager.py
"""

import json
import time
import logging
import sqlite3
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum
import requests
from collections import defaultdict

logger = logging.getLogger(__name__)

class PluginCategory(Enum):
    # Creator Economy Plugins
    CONTENT_CREATION = "content_creation"
    SOCIAL_MEDIA = "social_media"
    VIDEO_PRODUCTION = "video_production"
    DESIGN_GRAPHICS = "design_graphics"
    WRITING_EDITING = "writing_editing"
    STREAMING_LIVE = "streaming_live"
    MONETIZATION = "monetization"
    AUDIENCE_GROWTH = "audience_growth"
    
    # Business & Productivity
    CRM_SALES = "crm_sales"
    PROJECT_MANAGEMENT = "project_management"
    COMMUNICATION = "communication"
    AUTOMATION = "automation"
    ANALYTICS = "analytics"
    FINANCE_PAYMENTS = "finance_payments"
    MARKETING = "marketing"
    E_COMMERCE = "ecommerce"
    
    # Technical & Development
    DEVELOPMENT = "development"
    DATABASES = "databases"
    CLOUD_SERVICES = "cloud_services"
    AI_ML = "ai_ml"
    INFRASTRUCTURE = "infrastructure"
    SECURITY = "security"
    
    # Data & Information
    DATA_SCRAPING = "data_scraping"
    WEB_MONITORING = "web_monitoring"
    NEWS_RESEARCH = "news_research"
    COMPETITIVE_INTEL = "competitive_intel"
    MARKET_DATA = "market_data"
    INVISIBLE_COLLECTORS = "invisible_collectors"

class PluginTier(Enum):
    FREE = "free"
    LITE = "lite"
    PRO = "pro"
    AGENCY = "agency"
    ENTERPRISE = "enterprise"

class PluginPriority(Enum):
    CRITICAL = "critical"      # Core functionality
    HIGH = "high"             # Important features
    MEDIUM = "medium"         # Nice to have
    LOW = "low"              # Optional
    INVISIBLE = "invisible"   # Background scrapers

@dataclass
class PluginMetadata:
    id: str
    name: str
    description: str
    category: PluginCategory
    tier: PluginTier
    priority: PluginPriority
    price: float
    bundle: Optional[str]
    enabled: bool
    
    # Usage Analytics
    usage_count: int = 0
    last_used: Optional[datetime] = None
    success_rate: float = 100.0
    avg_response_time: float = 0.0
    
    # Monetization
    is_monetizable: bool = False
    revenue_potential: str = "low"  # low, medium, high, premium
    market_demand: int = 0  # 1-10 scale
    
    # Technical
    dependencies: List[str] = None
    api_requirements: List[str] = None
    rate_limits: Dict[str, int] = None
    
    # Creator Economy
    creator_tier: str = "basic"  # basic, creator, influencer, enterprise
    social_platforms: List[str] = None
    audience_size_req: int = 0

    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []
        if self.api_requirements is None:
            self.api_requirements = []
        if self.rate_limits is None:
            self.rate_limits = {}
        if self.social_platforms is None:
            self.social_platforms = []

class AdvancedPluginManager:
    """
    Advanced plugin management system with:
    - Intelligent categorization and discovery
    - Creator economy plugin marketplace
    - Invisible data collection plugins
    - Revenue optimization
    - Usage analytics and recommendations
    """
    
    def __init__(self, storage_path: str = "data"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        # Database setup
        self.db_path = self.storage_path / "advanced_plugins.db"
        self.init_database()
        
        # Plugin registry
        self.plugins: Dict[str, PluginMetadata] = {}
        self.plugin_instances = {}
        self.invisible_scrapers = {}
        
        # Load existing plugins and marketplace data
        self.load_plugin_registry()
        self.load_marketplace_data()
        
        logger.info("✅ Advanced Plugin Manager initialized")
    
    def init_database(self):
        """Initialize SQLite database for plugin management"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Plugin metadata table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS plugin_metadata (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        description TEXT,
                        category TEXT NOT NULL,
                        tier TEXT NOT NULL,
                        priority TEXT NOT NULL,
                        price REAL DEFAULT 0.0,
                        bundle TEXT,
                        enabled BOOLEAN DEFAULT FALSE,
                        usage_count INTEGER DEFAULT 0,
                        last_used TIMESTAMP,
                        success_rate REAL DEFAULT 100.0,
                        avg_response_time REAL DEFAULT 0.0,
                        is_monetizable BOOLEAN DEFAULT FALSE,
                        revenue_potential TEXT DEFAULT 'low',
                        market_demand INTEGER DEFAULT 0,
                        creator_tier TEXT DEFAULT 'basic',
                        audience_size_req INTEGER DEFAULT 0,
                        dependencies TEXT,
                        api_requirements TEXT,
                        rate_limits TEXT,
                        social_platforms TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Marketplace data
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS marketplace_plugins (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        category TEXT NOT NULL,
                        provider TEXT,
                        popularity_score INTEGER DEFAULT 0,
                        install_count INTEGER DEFAULT 0,
                        rating REAL DEFAULT 0.0,
                        price REAL DEFAULT 0.0,
                        api_url TEXT,
                        documentation_url TEXT,
                        is_scraped BOOLEAN DEFAULT FALSE,
                        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                logger.info("✅ Advanced plugin database initialized")
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize plugin database: {e}")
            raise
    
    def load_plugin_registry(self):
        """Load existing plugin configuration and create metadata"""
        try:
            # Load existing plugin config
            config_path = Path("plugins/plugin_config.json")
            if config_path.exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                
                # Convert to advanced metadata
                for plugin_id, plugin_config in config.items():
                    if plugin_id in ['tier_features']:
                        continue
                    
                    category = self._determine_category(plugin_id, plugin_config)
                    tier = PluginTier(plugin_config.get('tier_required', 'lite'))
                    priority = self._determine_priority(plugin_id, plugin_config)
                    
                    metadata = PluginMetadata(
                        id=plugin_id,
                        name=plugin_id.replace('_', ' ').title(),
                        description=self._generate_description(plugin_id, plugin_config),
                        category=category,
                        tier=tier,
                        priority=priority,
                        price=self._determine_price(plugin_config),
                        bundle=plugin_config.get('bundle'),
                        enabled=plugin_config.get('enabled', False),
                        is_monetizable=self._is_monetizable(category),
                        revenue_potential=self._assess_revenue_potential(category, plugin_id),
                        market_demand=self._assess_market_demand(plugin_id),
                        creator_tier=self._determine_creator_tier(plugin_id),
                        dependencies=self._extract_dependencies(plugin_config),
                        api_requirements=self._extract_api_requirements(plugin_config),
                        social_platforms=self._get_social_platforms(plugin_id)
                    )
                    
                    self.plugins[plugin_id] = metadata
                    self._save_plugin_metadata(metadata)
            
            logger.info(f"✅ Loaded {len(self.plugins)} plugins into advanced registry")
            
        except Exception as e:
            logger.error(f"❌ Failed to load plugin registry: {e}")
    
    def load_marketplace_data(self):
        """Load top creator plugins and invisible scrapers"""
        try:
            # Top Creator Economy Plugins
            top_creator_plugins = {
                # Social Media Management
                "buffer": {
                    "name": "Buffer",
                    "category": "social_media",
                    "provider": "Buffer Inc.",
                    "popularity_score": 95,
                    "rating": 4.8,
                    "price": 15.0,
                    "revenue_potential": "high"
                },
                "hootsuite": {
                    "name": "Hootsuite", 
                    "category": "social_media",
                    "provider": "Hootsuite Inc.",
                    "popularity_score": 92,
                    "rating": 4.6,
                    "price": 49.0,
                    "revenue_potential": "high"
                },
                "canva_pro": {
                    "name": "Canva Pro",
                    "category": "design_graphics", 
                    "provider": "Canva Pty Ltd",
                    "popularity_score": 98,
                    "rating": 4.9,
                    "price": 12.99,
                    "revenue_potential": "premium"
                },
                "grammarly": {
                    "name": "Grammarly",
                    "category": "writing_editing",
                    "provider": "Grammarly Inc.",
                    "popularity_score": 97,
                    "rating": 4.8,
                    "price": 12.0,
                    "revenue_potential": "high"
                },
                "loom": {
                    "name": "Loom",
                    "category": "video_production",
                    "provider": "Loom Inc.", 
                    "popularity_score": 89,
                    "rating": 4.7,
                    "price": 8.0,
                    "revenue_potential": "medium"
                },
                "patreon": {
                    "name": "Patreon",
                    "category": "monetization",
                    "provider": "Patreon Inc.",
                    "popularity_score": 92,
                    "rating": 4.5,
                    "price": 0.0,
                    "revenue_potential": "premium"
                }
            }
            
            # Invisible Data Scrapers
            invisible_scrapers = {
                "web_scraper_pro": {
                    "name": "Web Scraper Pro",
                    "category": "data_scraping",
                    "provider": "CAT CHAT Internal",
                    "popularity_score": 75,
                    "rating": 4.8,
                    "price": 0.0,
                    "priority": "invisible"
                },
                "news_aggregator": {
                    "name": "News Aggregator", 
                    "category": "news_research",
                    "provider": "CAT CHAT Internal",
                    "popularity_score": 80,
                    "rating": 4.7,
                    "price": 0.0,
                    "priority": "invisible"
                },
                "social_sentiment": {
                    "name": "Social Sentiment Tracker",
                    "category": "competitive_intel",
                    "provider": "CAT CHAT Internal",
                    "popularity_score": 78,
                    "rating": 4.6,
                    "price": 0.0,
                    "priority": "invisible"
                },
                "market_intel": {
                    "name": "Market Intelligence",
                    "category": "market_data",
                    "provider": "CAT CHAT Internal", 
                    "popularity_score": 82,
                    "rating": 4.9,
                    "price": 0.0,
                    "priority": "invisible"
                }
            }
            
            # Integration Plugins
            integration_plugins = {
                "zapier_native": {
                    "name": "Zapier Native Integration",
                    "category": "automation",
                    "provider": "Zapier Inc.",
                    "popularity_score": 95,
                    "rating": 4.8,
                    "price": 19.99,
                    "revenue_potential": "premium"
                },
                "slack_bot_framework": {
                    "name": "Slack Bot Framework",
                    "category": "communication", 
                    "provider": "Slack Technologies",
                    "popularity_score": 92,
                    "rating": 4.6,
                    "price": 0.0,
                    "revenue_potential": "high"
                },
                "hubspot_crm_native": {
                    "name": "HubSpot CRM Native",
                    "category": "crm_sales",
                    "provider": "HubSpot Inc.",
                    "popularity_score": 91,
                    "rating": 4.7,
                    "price": 45.0,
                    "revenue_potential": "premium"
                }
            }
            
            all_marketplace_plugins = {
                **top_creator_plugins,
                **invisible_scrapers,
                **integration_plugins
            }
            
            for plugin_id, plugin_data in all_marketplace_plugins.items():
                self._save_marketplace_plugin(plugin_id, plugin_data)
            
            logger.info(f"✅ Loaded {len(all_marketplace_plugins)} marketplace plugins")
            
        except Exception as e:
            logger.error(f"❌ Failed to load marketplace data: {e}")

    # Helper methods for categorization
    def _determine_category(self, plugin_id: str, config: Dict) -> PluginCategory:
        """Determine plugin category based on ID and config"""
        category_mapping = {
            # Social Media
            'buffer': PluginCategory.SOCIAL_MEDIA,
            'hootsuite': PluginCategory.SOCIAL_MEDIA,
            'twitter': PluginCategory.SOCIAL_MEDIA,
            'instagram': PluginCategory.SOCIAL_MEDIA,
            'facebook': PluginCategory.SOCIAL_MEDIA,
            'linkedin': PluginCategory.SOCIAL_MEDIA,
            'tiktok': PluginCategory.SOCIAL_MEDIA,
            
            # Design & Graphics
            'canva': PluginCategory.DESIGN_GRAPHICS,
            'adobe': PluginCategory.DESIGN_GRAPHICS,
            'figma': PluginCategory.DESIGN_GRAPHICS,
            
            # Video & Streaming
            'youtube': PluginCategory.VIDEO_PRODUCTION,
            'vimeo': PluginCategory.VIDEO_PRODUCTION,
            'twitch': PluginCategory.STREAMING_LIVE,
            
            # AI & Writing
            'openai': PluginCategory.AI_ML,
            'claude': PluginCategory.AI_ML,
            'anthropic': PluginCategory.AI_ML,
            'grammarly': PluginCategory.WRITING_EDITING,
            
            # Communication
            'slack': PluginCategory.COMMUNICATION,
            'discord': PluginCategory.COMMUNICATION,
            'teams': PluginCategory.COMMUNICATION,
            
            # CRM & Sales
            'hubspot': PluginCategory.CRM_SALES,
            'salesforce': PluginCategory.CRM_SALES,
            'pipedrive': PluginCategory.CRM_SALES,
            
            # E-commerce
            'shopify': PluginCategory.E_COMMERCE,
            'woocommerce': PluginCategory.E_COMMERCE,
            'etsy': PluginCategory.E_COMMERCE,
            
            # Payments
            'stripe': PluginCategory.FINANCE_PAYMENTS,
            'paypal': PluginCategory.FINANCE_PAYMENTS,
            'square': PluginCategory.FINANCE_PAYMENTS,
            
            # Automation
            'zapier': PluginCategory.AUTOMATION,
            'make': PluginCategory.AUTOMATION,
            
            # Analytics
            'google_analytics': PluginCategory.ANALYTICS,
            'mixpanel': PluginCategory.ANALYTICS,
            
            # Development
            'github': PluginCategory.DEVELOPMENT,
            'gitlab': PluginCategory.DEVELOPMENT,
            
            # Cloud
            'aws': PluginCategory.CLOUD_SERVICES,
            'gcp': PluginCategory.CLOUD_SERVICES,
            'azure': PluginCategory.CLOUD_SERVICES,
            
            # Databases
            'mongodb': PluginCategory.DATABASES,
            'postgresql': PluginCategory.DATABASES,
            'mysql': PluginCategory.DATABASES,
        }
        
        # Check for exact matches first
        for key, category in category_mapping.items():
            if key in plugin_id.lower():
                return category
        
        # Check bundle-based categorization
        bundle = config.get('bundle', '')
        if 'creator' in bundle:
            return PluginCategory.CONTENT_CREATION
        elif 'automation' in bundle:
            return PluginCategory.AUTOMATION
        elif 'communication' in bundle:
            return PluginCategory.COMMUNICATION
        elif 'design' in bundle:
            return PluginCategory.DESIGN_GRAPHICS
        
        # Default fallback
        return PluginCategory.AUTOMATION

    def _determine_priority(self, plugin_id: str, config: Dict) -> PluginPriority:
        """Determine plugin priority"""
        # Critical plugins (core functionality)
        critical_plugins = ['openai', 'claude', 'whisper', 'elevenlabs']
        if plugin_id in critical_plugins:
            return PluginPriority.CRITICAL
        
        # High priority (commonly used)
        high_priority = ['slack', 'github', 'notion', 'zapier', 'stripe']
        if plugin_id in high_priority:
            return PluginPriority.HIGH
        
        # Check if it's an invisible scraper
        if 'scraper' in plugin_id or 'monitor' in plugin_id or 'tracker' in plugin_id:
            return PluginPriority.INVISIBLE
        
        return PluginPriority.MEDIUM

    def _determine_price(self, config: Dict) -> float:
        """Determine plugin price based on config"""
        bundle = config.get('bundle', '')
        tier = config.get('tier_required', 'lite')
        
        tier_pricing = {
            'free': 0.0,
            'lite': 9.99,
            'pro': 29.99,
            'agency': 99.99,
            'enterprise': 299.99
        }
        
        return tier_pricing.get(tier, 0.0)

    def _is_monetizable(self, category: PluginCategory) -> bool:
        """Check if plugin category is monetizable"""
        high_monetization_categories = [
            PluginCategory.CONTENT_CREATION,
            PluginCategory.SOCIAL_MEDIA,
            PluginCategory.VIDEO_PRODUCTION,
            PluginCategory.DESIGN_GRAPHICS,
            PluginCategory.MONETIZATION,
            PluginCategory.CRM_SALES,
            PluginCategory.E_COMMERCE,
            PluginCategory.MARKETING,
            PluginCategory.FINANCE_PAYMENTS
        ]
        return category in high_monetization_categories

    def _assess_revenue_potential(self, category: PluginCategory, plugin_id: str) -> str:
        """Assess revenue potential of a plugin"""
        premium_plugins = ['adobe', 'salesforce', 'hubspot']
        high_value_plugins = ['stripe', 'shopify', 'youtube', 'patreon']
        
        if any(p in plugin_id for p in premium_plugins):
            return "premium"
        elif any(p in plugin_id for p in high_value_plugins):
            return "high"
        elif category in [PluginCategory.MONETIZATION, PluginCategory.CRM_SALES]:
            return "high"
        elif category in [PluginCategory.SOCIAL_MEDIA, PluginCategory.CONTENT_CREATION]:
            return "medium"
        else:
            return "low"

    def _assess_market_demand(self, plugin_id: str) -> int:
        """Assess market demand on 1-10 scale"""
        demand_scores = {
            'openai': 10,
            'claude': 9,
            'canva': 9,
            'shopify': 9,
            'stripe': 9,
            'youtube': 8,
            'slack': 8,
            'github': 8,
            'figma': 8,
            'notion': 7,
            'zapier': 7,
            'hubspot': 7
        }
        
        for key, score in demand_scores.items():
            if key in plugin_id:
                return score
        
        return 5  # Default medium demand

    def _determine_creator_tier(self, plugin_id: str) -> str:
        """Determine required creator tier"""
        enterprise_plugins = ['salesforce', 'adobe_enterprise', 'aws']
        influencer_plugins = ['adobe', 'hubspot', 'advanced_analytics']
        creator_plugins = ['canva', 'buffer', 'mailchimp', 'shopify']
        
        if any(p in plugin_id for p in enterprise_plugins):
            return "enterprise"
        elif any(p in plugin_id for p in influencer_plugins):
            return "influencer"
        elif any(p in plugin_id for p in creator_plugins):
            return "creator"
        else:
            return "basic"

    def _extract_dependencies(self, config: Dict) -> List[str]:
        """Extract plugin dependencies"""
        return []

    def _extract_api_requirements(self, config: Dict) -> List[str]:
        """Extract API requirements"""
        requirements = []
        if 'api_key' in str(config):
            requirements.append('api_key')
        if 'oauth' in str(config):
            requirements.append('oauth')
        return requirements

    def _get_social_platforms(self, plugin_id: str) -> List[str]:
        """Get supported social platforms for a plugin"""
        platform_mapping = {
            'youtube': ['youtube'],
            'twitch': ['twitch'],
            'twitter': ['twitter'],
            'instagram': ['instagram'],
            'facebook': ['facebook'],
            'linkedin': ['linkedin'],
            'buffer': ['twitter', 'facebook', 'instagram', 'linkedin'],
            'canva': ['all'],
            'adobe': ['all']
        }
        
        for key, platforms in platform_mapping.items():
            if key in plugin_id:
                return platforms
        
        return []

    def _generate_description(self, plugin_id: str, config: Dict) -> str:
        """Generate plugin description"""
        descriptions = {
            'openai': 'Advanced AI language model for chat, code, and creative tasks',
            'claude': 'Anthropic\'s Claude AI for thoughtful conversations and analysis',
            'canva': 'Professional design tools for graphics and visual content',
            'stripe': 'Payment processing and subscription management',
            'shopify': 'E-commerce platform integration for online stores',
            'slack': 'Team communication and collaboration platform',
            'github': 'Code repository and version control integration',
            'youtube': 'Video platform for content creation and analytics',
            'notion': 'All-in-one workspace for notes, databases, and collaboration'
        }
        
        return descriptions.get(plugin_id, f"Integration with {plugin_id.replace('_', ' ').title()}")

    def _save_plugin_metadata(self, metadata: PluginMetadata):
        """Save plugin metadata to database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO plugin_metadata 
                    (id, name, description, category, tier, priority, price, bundle, enabled,
                     is_monetizable, revenue_potential, market_demand, creator_tier, 
                     dependencies, api_requirements, social_platforms)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    metadata.id, metadata.name, metadata.description,
                    metadata.category.value, metadata.tier.value, metadata.priority.value,
                    metadata.price, metadata.bundle, metadata.enabled,
                    metadata.is_monetizable, metadata.revenue_potential, metadata.market_demand,
                    metadata.creator_tier, json.dumps(metadata.dependencies),
                    json.dumps(metadata.api_requirements), json.dumps(metadata.social_platforms)
                ))
                conn.commit()
        except Exception as e:
            logger.error(f"❌ Failed to save plugin metadata: {e}")

    def _save_marketplace_plugin(self, plugin_id: str, plugin_data: Dict):
        """Save marketplace plugin data"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO marketplace_plugins 
                    (id, name, category, provider, popularity_score, rating, price)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    plugin_id, plugin_data['name'], plugin_data['category'],
                    plugin_data.get('provider', ''), plugin_data.get('popularity_score', 0),
                    plugin_data.get('rating', 0.0), plugin_data.get('price', 0.0)
                ))
                conn.commit()
        except Exception as e:
            logger.error(f"❌ Failed to save marketplace plugin: {e}")

    # Public API methods
    def get_plugins_by_category(self, category: PluginCategory) -> List[PluginMetadata]:
        """Get all plugins in a specific category"""
        return [plugin for plugin in self.plugins.values() if plugin.category == category]

    def get_monetizable_plugins(self) -> List[PluginMetadata]:
        """Get all monetizable plugins"""
        return [plugin for plugin in self.plugins.values() if plugin.is_monetizable]

    def get_plugins_by_creator_tier(self, tier: str) -> List[PluginMetadata]:
        """Get plugins suitable for a creator tier"""
        return [plugin for plugin in self.plugins.values() if plugin.creator_tier == tier]

    def search_marketplace(self, query: str, category: str = None) -> List[Dict]:
        """Search marketplace plugins"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                sql = "SELECT * FROM marketplace_plugins WHERE name LIKE ? OR category LIKE ?"
                params = [f"%{query}%", f"%{query}%"]
                
                if category:
                    sql += " AND category = ?"
                    params.append(category)
                
                sql += " ORDER BY popularity_score DESC LIMIT 20"
                
                cursor.execute(sql, params)
                
                results = []
                for row in cursor.fetchall():
                    results.append({
                        'id': row[0],
                        'name': row[1],
                        'category': row[2],
                        'provider': row[3],
                        'popularity_score': row[4],
                        'rating': row[6],
                        'price': row[7]
                    })
                
                return results
                
        except Exception as e:
            logger.error(f"❌ Failed to search marketplace: {e}")
            return []

    def activate_invisible_scrapers(self):
        """Activate invisible data collection plugins"""
        try:
            invisible_plugins = [p for p in self.plugins.values() if p.priority == PluginPriority.INVISIBLE]
            
            for plugin in invisible_plugins:
                if not plugin.enabled:
                    plugin.enabled = True
                    self._save_plugin_metadata(plugin)
                    logger.info(f"✅ Activated invisible scraper: {plugin.name}")
            
            logger.info(f"✅ Activated {len(invisible_plugins)} invisible scrapers")
            
        except Exception as e:
            logger.error(f"❌ Failed to activate invisible scrapers: {e}")

    def get_plugin_statistics(self) -> Dict[str, Any]:
        """Get comprehensive plugin statistics"""
        try:
            stats = {
                'total_plugins': len(self.plugins),
                'enabled_plugins': len([p for p in self.plugins.values() if p.enabled]),
                'categories': {},
                'tiers': {},
                'revenue_potential': {},
                'monetizable_count': len(self.get_monetizable_plugins()),
                'invisible_scrapers': len([p for p in self.plugins.values() if p.priority == PluginPriority.INVISIBLE])
            }
            
            # Category breakdown
            for category in PluginCategory:
                count = len(self.get_plugins_by_category(category))
                if count > 0:
                    stats['categories'][category.value] = count
            
            # Revenue potential breakdown
            for potential in ['low', 'medium', 'high', 'premium']:
                count = len([p for p in self.plugins.values() if p.revenue_potential == potential])
                if count > 0:
                    stats['revenue_potential'][potential] = count
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ Failed to get plugin statistics: {e}")
            return {}

# Create global instance
advanced_plugin_manager = AdvancedPluginManager()
