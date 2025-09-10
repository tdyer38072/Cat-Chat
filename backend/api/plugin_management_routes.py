#!/usr/bin/env python3
"""
Advanced Plugin Management API Routes
RESTful API for plugin categorization, marketplace, and invisible scrapers
Location: backend/api/plugin_management_routes.py
"""

from flask import Blueprint, request, jsonify, current_app
import logging
from datetime import datetime
import asyncio
from typing import Dict, List, Any

# Import our advanced plugin management system
from plugin_management.advanced_plugin_manager import (
    advanced_plugin_manager, 
    PluginCategory, 
    PluginTier, 
    PluginPriority
)
from plugin_management.creator_marketplace import creator_marketplace

logger = logging.getLogger(__name__)

# Create Plugin Management Blueprint
plugin_mgmt_bp = Blueprint('plugin_management', __name__, url_prefix='/api/plugins')

# === PLUGIN DISCOVERY & CATEGORIZATION ===

@plugin_mgmt_bp.route('/health', methods=['GET'])
def plugin_health():
    """Plugin management system health check"""
    try:
        stats = advanced_plugin_manager.get_plugin_statistics()
        marketplace_data = creator_marketplace.get_all_plugins()
        
        return jsonify({
            "status": "healthy",
            "plugin_management": {
                "advanced_categorization": True,
                "marketplace_integration": True,
                "invisible_scrapers": True,
                "creator_recommendations": True
            },
            "statistics": {
                "total_plugins": stats.get('total_plugins', 0),
                "enabled_plugins": stats.get('enabled_plugins', 0),
                "monetizable_plugins": stats.get('monetizable_count', 0),
                "invisible_scrapers": stats.get('invisible_scrapers', 0),
                "marketplace_plugins": marketplace_data.get('total_count', 0)
            },
            "categories_available": list(PluginCategory.__members__.keys()),
            "tiers_available": list(PluginTier.__members__.keys()),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Plugin management health check failed: {e}")
        return jsonify({"status": "error", "error": str(e)}), 500

@plugin_mgmt_bp.route('/categories', methods=['GET'])
def get_plugin_categories():
    """Get all plugin categories with counts"""
    try:
        stats = advanced_plugin_manager.get_plugin_statistics()
        categories = stats.get('categories', {})
        
        category_details = []
        for category_name, count in categories.items():
            try:
                category_enum = PluginCategory(category_name)
                plugins = advanced_plugin_manager.get_plugins_by_category(category_enum)
                
                category_details.append({
                    "category": category_name,
                    "display_name": category_name.replace('_', ' ').title(),
                    "plugin_count": count,
                    "enabled_count": len([p for p in plugins if p.enabled]),
                    "monetizable_count": len([p for p in plugins if p.is_monetizable]),
                    "average_price": sum(p.price for p in plugins) / len(plugins) if plugins else 0,
                    "top_plugins": [
                        {
                            "id": p.id,
                            "name": p.name,
                            "price": p.price,
                            "revenue_potential": p.revenue_potential
                        } for p in sorted(plugins, key=lambda x: x.market_demand, reverse=True)[:3]
                    ]
                })
            except ValueError:
                # Handle invalid category enum
                continue
        
        return jsonify({
            "success": True,
            "categories": category_details,
            "total_categories": len(category_details),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get plugin categories: {e}")
        return jsonify({"error": str(e)}), 500

@plugin_mgmt_bp.route('/search', methods=['GET'])
def search_plugins():
    """Search plugins with advanced filtering"""
    try:
        # Get query parameters
        query = request.args.get('q', '')
        category = request.args.get('category')
        tier = request.args.get('tier')
        price_min = request.args.get('price_min', type=float)
        price_max = request.args.get('price_max', type=float)
        monetizable_only = request.args.get('monetizable', 'false').lower() == 'true'
        creator_tier = request.args.get('creator_tier')
        
        # Start with all plugins
        all_plugins = list(advanced_plugin_manager.plugins.values())
        
        # Apply filters
        filtered_plugins = []
        for plugin in all_plugins:
            # Text search
            if query and query.lower() not in plugin.name.lower() and query.lower() not in plugin.description.lower():
                continue
            
            # Category filter
            if category and plugin.category.value != category:
                continue
            
            # Tier filter
            if tier and plugin.tier.value != tier:
                continue
            
            # Price filters
            if price_min is not None and plugin.price < price_min:
                continue
            if price_max is not None and plugin.price > price_max:
                continue
            
            # Monetizable filter
            if monetizable_only and not plugin.is_monetizable:
                continue
            
            # Creator tier filter
            if creator_tier and plugin.creator_tier != creator_tier:
                continue
            
            filtered_plugins.append(plugin)
        
        # Convert to response format
        results = []
        for plugin in filtered_plugins:
            results.append({
                "id": plugin.id,
                "name": plugin.name,
                "description": plugin.description,
                "category": plugin.category.value,
                "tier": plugin.tier.value,
                "priority": plugin.priority.value,
                "price": plugin.price,
                "bundle": plugin.bundle,
                "enabled": plugin.enabled,
                "is_monetizable": plugin.is_monetizable,
                "revenue_potential": plugin.revenue_potential,
                "market_demand": plugin.market_demand,
                "creator_tier": plugin.creator_tier,
                "social_platforms": plugin.social_platforms
            })
        
        return jsonify({
            "success": True,
            "results": results,
            "total_results": len(results),
            "query": query,
            "filters_applied": {
                "category": category,
                "tier": tier,
                "price_min": price_min,
                "price_max": price_max,
                "monetizable_only": monetizable_only,
                "creator_tier": creator_tier
            },
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Plugin search failed: {e}")
        return jsonify({"error": str(e)}), 500

# === MARKETPLACE INTEGRATION ===

@plugin_mgmt_bp.route('/marketplace', methods=['GET'])
def get_marketplace():
    """Get complete plugin marketplace"""
    try:
        marketplace_data = creator_marketplace.get_all_plugins()
        
        return jsonify({
            "success": True,
            "marketplace": marketplace_data,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get marketplace: {e}")
        return jsonify({"error": str(e)}), 500

@plugin_mgmt_bp.route('/marketplace/search', methods=['GET'])
def search_marketplace():
    """Search marketplace plugins"""
    try:
        query = request.args.get('q', '')
        category = request.args.get('category')
        
        results = advanced_plugin_manager.search_marketplace(query, category)
        
        return jsonify({
            "success": True,
            "results": results,
            "total_results": len(results),
            "query": query,
            "category": category,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Marketplace search failed: {e}")
        return jsonify({"error": str(e)}), 500

@plugin_mgmt_bp.route('/recommendations', methods=['POST'])
def get_plugin_recommendations():
    """Get personalized plugin recommendations"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 'default_user')
        user_profile = data.get('profile', {})
        
        # Default profile if none provided
        if not user_profile:
            user_profile = {
                'creator_tier': 'creator',
                'monthly_budget': 100.0,
                'interests': ['content_creation', 'social_media'],
                'platforms': ['instagram', 'youtube', 'twitter']
            }
        
        # Get recommendations from advanced plugin manager
        recommendations = advanced_plugin_manager.get_plugin_recommendations(user_id, user_profile)
        
        # Get creator-specific recommendations
        creator_recommendations = creator_marketplace.get_recommendations_for_creator(user_profile)
        
        return jsonify({
            "success": True,
            "user_id": user_id,
            "profile": user_profile,
            "general_recommendations": recommendations,
            "creator_recommendations": creator_recommendations,
            "total_recommendations": len(recommendations) + len(creator_recommendations),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get recommendations: {e}")
        return jsonify({"error": str(e)}), 500

# === INVISIBLE SCRAPERS ===

@plugin_mgmt_bp.route('/invisible-scrapers', methods=['GET'])
def get_invisible_scrapers():
    """Get all invisible data scrapers"""
    try:
        invisible_plugins = [
            p for p in advanced_plugin_manager.plugins.values() 
            if p.priority == PluginPriority.INVISIBLE
        ]
        
        scrapers_data = creator_marketplace.invisible_scrapers
        
        scrapers_list = []
        for plugin in invisible_plugins:
            scraper_detail = scrapers_data.get(plugin.id, {})
            scrapers_list.append({
                "id": plugin.id,
                "name": plugin.name,
                "category": plugin.category.value,
                "enabled": plugin.enabled,
                "stealth_level": scraper_detail.get('stealth_level', 5),
                "capabilities": scraper_detail.get('capabilities', []),
                "target_sites": scraper_detail.get('target_sites', []),
                "update_frequency": scraper_detail.get('update_frequency', 'daily'),
                "data_retention": scraper_detail.get('data_retention', '30_days')
            })
        
        return jsonify({
            "success": True,
            "invisible_scrapers": scrapers_list,
            "total_scrapers": len(scrapers_list),
            "enabled_scrapers": len([s for s in scrapers_list if s["enabled"]]),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get invisible scrapers: {e}")
        return jsonify({"error": str(e)}), 500

@plugin_mgmt_bp.route('/invisible-scrapers/activate', methods=['POST'])
def activate_invisible_scrapers():
    """Activate invisible data scrapers"""
    try:
        # Activate scrapers in plugin manager
        advanced_plugin_manager.activate_invisible_scrapers()
        
        # Activate in marketplace (async)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        activation_results = loop.run_until_complete(
            creator_marketplace.activate_invisible_scrapers()
        )
        loop.close()
        
        return jsonify({
            "success": True,
            "activation_results": activation_results,
            "message": "Invisible data scrapers activated successfully",
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to activate invisible scrapers: {e}")
        return jsonify({"error": str(e)}), 500

# === PLUGIN MANAGEMENT ===

@plugin_mgmt_bp.route('/<plugin_id>/enable', methods=['POST'])
def enable_plugin(plugin_id):
    """Enable a specific plugin"""
    try:
        if plugin_id not in advanced_plugin_manager.plugins:
            return jsonify({"error": "Plugin not found"}), 404
        
        plugin = advanced_plugin_manager.plugins[plugin_id]
        plugin.enabled = True
        advanced_plugin_manager._save_plugin_metadata(plugin)
        
        return jsonify({
            "success": True,
            "plugin_id": plugin_id,
            "name": plugin.name,
            "enabled": plugin.enabled,
            "message": f"Plugin '{plugin.name}' enabled successfully",
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to enable plugin {plugin_id}: {e}")
        return jsonify({"error": str(e)}), 500

@plugin_mgmt_bp.route('/<plugin_id>/disable', methods=['POST'])
def disable_plugin(plugin_id):
    """Disable a specific plugin"""
    try:
        if plugin_id not in advanced_plugin_manager.plugins:
            return jsonify({"error": "Plugin not found"}), 404
        
        plugin = advanced_plugin_manager.plugins[plugin_id]
        plugin.enabled = False
        advanced_plugin_manager._save_plugin_metadata(plugin)
        
        return jsonify({
            "success": True,
            "plugin_id": plugin_id,
            "name": plugin.name,
            "enabled": plugin.enabled,
            "message": f"Plugin '{plugin.name}' disabled successfully",
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to disable plugin {plugin_id}: {e}")
        return jsonify({"error": str(e)}), 500

@plugin_mgmt_bp.route('/<plugin_id>', methods=['GET'])
def get_plugin_details(plugin_id):
    """Get detailed information about a specific plugin"""
    try:
        if plugin_id not in advanced_plugin_manager.plugins:
            return jsonify({"error": "Plugin not found"}), 404
        
        plugin = advanced_plugin_manager.plugins[plugin_id]
        
        # Get marketplace data if available
        marketplace_data = creator_marketplace.get_all_plugins()
        creator_plugin = marketplace_data["creator_plugins"].get(plugin_id, {})
        
        plugin_details = {
            "id": plugin.id,
            "name": plugin.name,
            "description": plugin.description,
            "category": plugin.category.value,
            "tier": plugin.tier.value,
            "priority": plugin.priority.value,
            "price": plugin.price,
            "bundle": plugin.bundle,
            "enabled": plugin.enabled,
            "usage_count": plugin.usage_count,
            "last_used": plugin.last_used.isoformat() if plugin.last_used else None,
            "success_rate": plugin.success_rate,
            "avg_response_time": plugin.avg_response_time,
            "is_monetizable": plugin.is_monetizable,
            "revenue_potential": plugin.revenue_potential,
            "market_demand": plugin.market_demand,
            "creator_tier": plugin.creator_tier,
            "social_platforms": plugin.social_platforms,
            "dependencies": plugin.dependencies,
            "api_requirements": plugin.api_requirements,
            "rate_limits": plugin.rate_limits,
            
            # Marketplace data
            "marketplace_info": creator_plugin
        }
        
        return jsonify({
            "success": True,
            "plugin": plugin_details,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get plugin details for {plugin_id}: {e}")
        return jsonify({"error": str(e)}), 500

# === STATISTICS & ANALYTICS ===

@plugin_mgmt_bp.route('/statistics', methods=['GET'])
def get_plugin_statistics():
    """Get comprehensive plugin statistics"""
    try:
        stats = advanced_plugin_manager.get_plugin_statistics()
        marketplace_data = creator_marketplace.get_all_plugins()
        
        enhanced_stats = {
            **stats,
            "marketplace": {
                "total_marketplace_plugins": marketplace_data.get('total_count', 0),
                "creator_plugins": len(marketplace_data.get('creator_plugins', {})),
                "invisible_scrapers": len(marketplace_data.get('invisible_scrapers', {})),
                "integrations": len(marketplace_data.get('integrations', {}))
            },
            "breakdown": {
                "categories": marketplace_data.get('categories', {}),
                "pricing_tiers": marketplace_data.get('pricing_tiers', {}),
                "creator_tiers": marketplace_data.get('creator_tiers', {})
            }
        }
        
        return jsonify({
            "success": True,
            "statistics": enhanced_stats,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Failed to get plugin statistics: {e}")
        return jsonify({"error": str(e)}), 500

# === BULK OPERATIONS ===

@plugin_mgmt_bp.route('/bulk/enable', methods=['POST'])
def bulk_enable_plugins():
    """Enable multiple plugins at once"""
    try:
        data = request.get_json()
        plugin_ids = data.get('plugin_ids', [])
        
        if not plugin_ids:
            return jsonify({"error": "No plugin IDs provided"}), 400
        
        results = {"enabled": [], "failed": [], "not_found": []}
        
        for plugin_id in plugin_ids:
            if plugin_id not in advanced_plugin_manager.plugins:
                results["not_found"].append(plugin_id)
                continue
            
            try:
                plugin = advanced_plugin_manager.plugins[plugin_id]
                plugin.enabled = True
                advanced_plugin_manager._save_plugin_metadata(plugin)
                results["enabled"].append({
                    "id": plugin_id,
                    "name": plugin.name
                })
            except Exception as e:
                results["failed"].append({
                    "id": plugin_id,
                    "error": str(e)
                })
        
        return jsonify({
            "success": True,
            "results": results,
            "total_requested": len(plugin_ids),
            "total_enabled": len(results["enabled"]),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Bulk enable failed: {e}")
        return jsonify({"error": str(e)}), 500

# Register blueprint
def register_plugin_management_routes(app):
    """Register plugin management routes with Flask app"""
    app.register_blueprint(plugin_mgmt_bp)
    logger.info("✅ Advanced plugin management routes registered")

# Export for use in main app
__all__ = ['plugin_mgmt_bp', 'register_plugin_management_routes']
