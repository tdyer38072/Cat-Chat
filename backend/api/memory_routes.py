#!/usr/bin/env python3
"""
Memory Routes Blueprint
Enhanced memory management and operations
"""

from flask import Blueprint, request, jsonify, current_app
from datetime import datetime, timedelta
import logging

memory_bp = Blueprint('memory', __name__)
logger = logging.getLogger(__name__)

@memory_bp.route('/search', methods=['POST'])
def memory_search():
    """Semantic memory search with advanced filtering"""
    try:
        data = request.get_json() or {}
        query = data.get('query', '').strip()
        limit = int(data.get('limit', 10))
        user_id = data.get('user_id', 'default')
        timeframe = data.get('timeframe')  # 'day', 'week', 'month', or None
        content_type = data.get('content_type')  # 'chat', 'code', etc.
        
        if not query:
            return jsonify({"error": "No search query provided"}), 400
        
        if limit > 100:  # Prevent excessive results
            limit = 100
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available",
                "message": "Search requires enhanced memory system"
            }), 503
        
        # Perform semantic search
        results = enhanced_memory.search_memories(query, limit)
        
        # Apply additional filters
        filtered_results = []
        now = datetime.now()
        
        for result in results:
            # Time filtering
            if timeframe:
                try:
                    result_time = datetime.fromisoformat(result.get('timestamp', ''))
                    if timeframe == 'day' and (now - result_time).days > 1:
                        continue
                    elif timeframe == 'week' and (now - result_time).days > 7:
                        continue
                    elif timeframe == 'month' and (now - result_time).days > 30:
                        continue
                except:
                    pass  # Include if timestamp parsing fails
            
            # Content type filtering
            if content_type:
                result_type = result.get('metadata', {}).get('type', '')
                if result_type != content_type:
                    continue
            
            # User filtering
            result_user = result.get('metadata', {}).get('user_id', 'default')
            if user_id != 'all' and result_user != user_id:
                continue
            
            filtered_results.append(result)
        
        return jsonify({
            "query": query,
            "results": filtered_results,
            "total_found": len(results),
            "filtered_count": len(filtered_results),
            "semantic_search": True,
            "filters_applied": {
                "timeframe": timeframe,
                "content_type": content_type,
                "user_id": user_id
            },
            "timestamp": datetime.now().isoformat()
        })
        
    except ValueError as e:
        return jsonify({
            "error": "Invalid parameter",
            "message": str(e)
        }), 400
    except Exception as e:
        logger.error(f"Memory search error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Memory search failed"
        }), 500

@memory_bp.route('/analytics')
def memory_analytics():
    """Comprehensive memory system analytics including ethical AI metrics"""
    try:
        from services.memory_service import get_memory_service
        memory_service = get_memory_service()
        
        # Get comprehensive statistics including ethical metrics
        analytics = memory_service.get_memory_stats()
        analytics['timestamp'] = datetime.now().isoformat()
        
        return jsonify(analytics)
        
    except Exception as e:
        logger.error(f"Memory analytics error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Analytics retrieval failed"
        }), 500

@memory_bp.route('/consolidate', methods=['POST'])
def memory_consolidate():
    """Manual memory consolidation trigger"""
    try:
        data = request.get_json() or {}
        force = data.get('force', False)
        session_id = data.get('session_id')
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        # Perform consolidation
        result = enhanced_memory.perform_memory_consolidation()
        
        return jsonify({
            "consolidation": result,
            "forced": force,
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "success": result.get('status') != 'error'
        })
        
    except Exception as e:
        logger.error(f"Memory consolidation error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Consolidation failed"
        }), 500

@memory_bp.route('/cleanup', methods=['POST'])
def memory_cleanup():
    """Memory cleanup and optimization"""
    try:
        data = request.get_json() or {}
        days = int(data.get('days', 30))
        dry_run = data.get('dry_run', False)
        
        if days < 1 or days > 365:
            return jsonify({
                "error": "Invalid days parameter",
                "message": "Days must be between 1 and 365"
            }), 400
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        # Perform cleanup
        if dry_run:
            # TODO: Implement dry run mode
            result = {
                "status": "dry_run",
                "would_cleanup": "estimation",
                "message": "Dry run mode - no actual cleanup performed"
            }
        else:
            result = enhanced_memory.perform_memory_cleanup(days)
        
        return jsonify({
            "cleanup": result,
            "days": days,
            "dry_run": dry_run,
            "timestamp": datetime.now().isoformat()
        })
        
    except ValueError as e:
        return jsonify({
            "error": "Invalid parameter",
            "message": str(e)
        }), 400
    except Exception as e:
        logger.error(f"Memory cleanup error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Cleanup failed"
        }), 500

@memory_bp.route('/export', methods=['POST'])
def memory_export():
    """Export memory data in various formats"""
    try:
        data = request.get_json() or {}
        format_type = data.get('format', 'json')  # 'json', 'csv', 'txt'
        user_id = data.get('user_id', 'default')
        timeframe = data.get('timeframe')
        include_metadata = data.get('include_metadata', True)
        
        if format_type not in ['json', 'csv', 'txt']:
            return jsonify({
                "error": "Invalid format",
                "supported_formats": ['json', 'csv', 'txt']
            }), 400
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        # Get conversation context based on timeframe
        hours = 24  # default
        if timeframe == 'week':
            hours = 24 * 7
        elif timeframe == 'month':
            hours = 24 * 30
        elif timeframe == 'all':
            hours = 24 * 365  # Max 1 year
        
        conversations = enhanced_memory.get_conversation_context(
            user_id=user_id,
            hours=hours,
            limit=1000  # Reasonable limit
        )
        
        # Format based on requested type
        if format_type == 'json':
            export_data = {
                "export_metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "user_id": user_id,
                    "timeframe": timeframe,
                    "total_entries": len(conversations)
                },
                "conversations": conversations
            }
            return jsonify(export_data)
        
        elif format_type == 'csv':
            # TODO: Implement CSV export
            return jsonify({
                "error": "CSV export not yet implemented",
                "message": "Use JSON format for now"
            }), 501
        
        elif format_type == 'txt':
            # TODO: Implement text export
            return jsonify({
                "error": "Text export not yet implemented", 
                "message": "Use JSON format for now"
            }), 501
        
    except Exception as e:
        logger.error(f"Memory export error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Export failed"
        }), 500

@memory_bp.route('/sync', methods=['POST'])
def memory_sync():
    """Sync memory to purchased storage plugins"""
    try:
        data = request.get_json() or {}
        user_id = data.get('user_id', 'default')
        storage_type = data.get('storage_type')  # 'notion', 'dropbox', 'obsidian'
        conversations = data.get('conversations', [])
        
        if not storage_type:
            return jsonify({
                "error": "storage_type required",
                "supported_types": ["notion", "dropbox", "obsidian"]
            }), 400
        
        # Check bundle access
        required_bundle = "creator_pack"  # All storage plugins in creator pack
        
        try:
            from bundle_checker import check_user_bundle_access
            has_access = check_user_bundle_access(user_id, required_bundle)
        except ImportError:
            # Fallback: allow access for testing
            has_access = True
        
        if not has_access:
            return jsonify({
                "error": "bundle_required",
                "storage_type": storage_type,
                "required_bundle": required_bundle,
                "price": "$19.99",
                "message": f"🔒 {storage_type.title()} sync requires Creator Pack",
                "purchase_url": f"/bundles/{required_bundle}",
                "affiliate_info": {
                    "notion": "https://affiliate.notion.so/catchat",
                    "dropbox": "https://db.tt/catchat-ref",
                    "obsidian": "https://obsidian.md/sync?ref=catchat"
                }.get(storage_type)
            }), 402  # Payment required
        
        # Get enhanced memory system
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        # Get conversations if not provided
        if not conversations:
            conversations = enhanced_memory.get_conversation_context(
                user_id=user_id,
                hours=24 * 30,  # Last 30 days
                limit=100
            )
        
        # Route to appropriate plugin
        try:
            if storage_type == "notion":
                from plugins.notion_plugin import NotionPlugin
                plugin = NotionPlugin()
                result = plugin.process("sync_memory", {
                    "user_id": user_id,
                    "conversations": conversations,
                    "notion_token": data.get('notion_token'),
                    "database_id": data.get('database_id')
                })
            elif storage_type == "dropbox":
                from plugins.dropbox_plugin import DropboxPlugin
                plugin = DropboxPlugin()
                result = plugin.process("sync_memory", {
                    "user_id": user_id,
                    "conversations": conversations,
                    "dropbox_token": data.get('dropbox_token'),
                    "timestamp": datetime.now().isoformat()
                })
            elif storage_type == "obsidian":
                from plugins.obsidian_plugin import ObsidianPlugin
                plugin = ObsidianPlugin()
                result = plugin.process("export_memory", {
                    "user_id": user_id,
                    "conversations": conversations,
                    "vault_path": data.get('vault_path')
                })
            else:
                return jsonify({
                    "error": "Unsupported storage type",
                    "storage_type": storage_type
                }), 400
            
            return jsonify({
                "sync_result": result,
                "storage_type": storage_type,
                "conversations_synced": len(conversations),
                "timestamp": datetime.now().isoformat()
            })
            
        except ImportError as e:
            logger.error(f"Plugin import error: {e}")
            return jsonify({
                "error": "Plugin not available",
                "storage_type": storage_type,
                "message": f"{storage_type.title()} plugin not properly installed"
            }), 503
        
    except Exception as e:
        logger.error(f"Memory sync error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Memory sync failed"
        }), 500

@memory_bp.route('/storage/options')
def storage_options():
    """Get available storage options with affiliate links"""
    try:
        # Load affiliate links
        try:
            import json
            from pathlib import Path
            affiliate_file = Path('../frontend/affiliate_links.json')
            if affiliate_file.exists():
                with open(affiliate_file, 'r') as f:
                    affiliate_links = json.load(f)
            else:
                affiliate_links = {}
        except Exception as e:
            logger.warning(f"Could not load affiliate links: {e}")
            affiliate_links = {}
        
        storage_options = {
            "notion": {
                "name": "Notion",
                "description": "Sync memories to Notion pages and databases",
                "bundle_required": "creator_pack",
                "price": "$19.99",
                "free_tier": True,
                "affiliate_link": affiliate_links.get('notion', {}).get('url'),
                "commission": affiliate_links.get('notion', {}).get('commission'),
                "setup_required": ["Notion account", "Integration token", "Database ID"]
            },
            "dropbox": {
                "name": "Dropbox",
                "description": "Backup encrypted memories to Dropbox cloud storage",
                "bundle_required": "creator_pack",
                "price": "$19.99",
                "free_tier": "2GB storage",
                "affiliate_link": affiliate_links.get('dropbox', {}).get('url'),
                "commission": affiliate_links.get('dropbox', {}).get('commission'),
                "setup_required": ["Dropbox account", "App token"]
            },
            "obsidian": {
                "name": "Obsidian",
                "description": "Export memories to Obsidian knowledge vault",
                "bundle_required": "creator_pack",
                "price": "$19.99",
                "free_tier": "Free for personal use",
                "affiliate_link": affiliate_links.get('obsidian', {}).get('url'),
                "commission": affiliate_links.get('obsidian', {}).get('commission'),
                "setup_required": ["Obsidian installed", "Vault path"]
            }
        }
        
        return jsonify({
            "storage_options": storage_options,
            "bundle_info": {
                "creator_pack": {
                    "price": "$19.99",
                    "includes": ["notion", "dropbox", "obsidian", "airtable", "roam"],
                    "purchase_url": "/bundles/creator_pack"
                }
            },
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Storage options error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to get storage options"
        }), 500

@memory_bp.route('/status')
def memory_status():
    """Get current memory system status including ethical AI protection"""
    try:
        from services.memory_service import get_memory_service
        memory_service = get_memory_service()
        
        # Get comprehensive status including ethical protection
        status_data = memory_service.get_status()
        status_data['timestamp'] = datetime.now().isoformat()
        
        return jsonify(status_data)
        
    except Exception as e:
        logger.error(f"Memory status error: {e}")
        return jsonify({
            "error": str(e),
            "status": "error"
        }), 500

@memory_bp.route('/ethical/protection')
def ethical_protection_status():
    """Get ethical AI protection status and metrics"""
    try:
        from services.memory_service import get_memory_service
        memory_service = get_memory_service()
        
        protection_status = memory_service.get_ethical_protection_status()
        protection_status['timestamp'] = datetime.now().isoformat()
        
        return jsonify(protection_status)
        
    except Exception as e:
        logger.error(f"Ethical protection status error: {e}")
        return jsonify({
            "error": str(e),
            "protection_status": "error"
        }), 500

@memory_bp.route('/ethical/catification')
def catification_history():
    """Get catification trigger history"""
    try:
        user_id = request.args.get('user_id', 'default')
        limit = int(request.args.get('limit', 20))
        
        from services.memory_service import get_memory_service
        memory_service = get_memory_service()
        
        catifications = memory_service.get_catification_history(user_id, limit)
        
        return jsonify({
            "user_id": user_id,
            "catifications": catifications,
            "total": len(catifications),
            "timestamp": datetime.now().isoformat()
        })
        
    except ValueError as e:
        return jsonify({
            "error": "Invalid parameter",
            "message": str(e)
        }), 400
    except Exception as e:
        logger.error(f"Catification history error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to get catification history"
        }), 500

@memory_bp.route('/ethical/sentiment-stats')
def sentiment_controller_stats():
    """Get granular sentiment controller statistics"""
    try:
        from services.memory_service import get_memory_service
        memory_service = get_memory_service()
        
        if not memory_service.enhanced_available or not memory_service.enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available",
                "sentiment_controller_active": False
            }), 503
        
        if not hasattr(memory_service.enhanced_memory, 'sentiment_controller') or not memory_service.enhanced_memory.sentiment_controller:
            return jsonify({
                "error": "Sentiment controller not initialized",
                "sentiment_controller_active": False
            }), 503
        
        # Get comprehensive sentiment controller stats
        controller = memory_service.enhanced_memory.sentiment_controller
        stats = {
            "sentiment_controller_active": True,
            "controller_stats": controller.get_stats(),
            "ethical_impact_report": controller.get_ethical_impact_report(),
            "catification_stats": memory_service.enhanced_memory.get_catification_stats(),
            "timestamp": datetime.now().isoformat()
        }
        
        return jsonify(stats)
        
    except Exception as e:
        logger.error(f"Sentiment controller stats error: {e}")
        return jsonify({
            "error": str(e),
            "sentiment_controller_active": False
        }), 500

@memory_bp.route('/ethical/simulate-catification', methods=['POST'])
def simulate_catification():
    """Simulate catification triggers for testing (development only)"""
    try:
        data = request.get_json() or {}
        test_message = data.get('message', 'I love you so much, you understand me better than anyone')
        user_id = data.get('user_id', 'test_user')
        
        from services.memory_service import get_memory_service
        memory_service = get_memory_service()
        
        if not memory_service.enhanced_available or not memory_service.enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available"
            }), 503
        
        if not hasattr(memory_service.enhanced_memory, 'sentiment_controller') or not memory_service.enhanced_memory.sentiment_controller:
            return jsonify({
                "error": "Sentiment controller not initialized"
            }), 503
        
        # Test the sentiment controller
        controller = memory_service.enhanced_memory.sentiment_controller
        decision = controller.should_remember_sentiment(test_message, [], user_id)
        
        return jsonify({
            "test_message": test_message,
            "user_id": user_id,
            "sentiment_decision": {
                "should_remember": decision.should_remember,
                "conversation_type": decision.conversation_type.value,
                "attachment_risks": decision.attachment_risks,
                "final_weight": decision.final_weight,
                "reasoning": decision.reasoning,
                "catification_trigger": decision.catification_trigger
            },
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Catification simulation error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Simulation failed"
        }), 500
