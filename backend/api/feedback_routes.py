#!/usr/bin/env python3
"""
Feedback Routes Blueprint
User feedback processing and learning
"""

from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
import logging

feedback_bp = Blueprint('feedback', __name__)
logger = logging.getLogger(__name__)

@feedback_bp.route('/', methods=['POST'])
def process_feedback():
    """Process user feedback (cat paw system)"""
    try:
        data = request.get_json() or {}
        
        # Required fields
        message_id = data.get('message_id')
        feedback = data.get('feedback')  # 'yes' or 'no'
        
        if not message_id or not feedback:
            return jsonify({
                "error": "message_id and feedback are required"
            }), 400
        
        if feedback not in ['yes', 'no']:
            return jsonify({
                "error": "feedback must be 'yes' or 'no'"
            }), 400
        
        # Optional fields
        message_content = data.get('message_content', '')
        user_query = data.get('user_query', '')
        user_id = data.get('user_id', 'default')
        persona_id = data.get('persona_id', 'default')
        
        # Get enhanced memory service
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if enhanced_memory:
            try:
                # Process feedback with enhanced memory
                insights = enhanced_memory.process_feedback(
                    message_id=message_id,
                    feedback=feedback,
                    message_content=message_content,
                    user_query=user_query,
                    topic=None  # Will be auto-detected
                )
                
                return jsonify({
                    "status": "success",
                    "feedback_processed": True,
                    "message_id": message_id,
                    "feedback": feedback,
                    "insights": insights,
                    "enhanced_learning": True,
                    "timestamp": datetime.now().isoformat()
                })
                
            except Exception as e:
                logger.warning(f"Enhanced feedback processing failed: {e}")
                # Fall back to basic feedback storage
        
        # Basic feedback storage
        feedback_entry = {
            "message_id": message_id,
            "feedback": feedback,
            "user_id": user_id,
            "persona_id": persona_id,
            "message_content": message_content[:200],  # Truncate for storage
            "user_query": user_query[:200],  # Truncate for storage
            "timestamp": datetime.now().isoformat()
        }
        
        # Store in basic feedback log
        self._store_basic_feedback(feedback_entry)
        
        return jsonify({
            "status": "success",
            "feedback_processed": True,
            "message_id": message_id,
            "feedback": feedback,
            "enhanced_learning": False,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Feedback processing error: {e}")
        return jsonify({"error": str(e)}), 500

@feedback_bp.route('/stats', methods=['GET'])
def feedback_stats():
    """Get feedback statistics"""
    try:
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if enhanced_memory:
            try:
                stats = enhanced_memory.get_feedback_stats()
                return jsonify({
                    "status": "success",
                    "stats": stats,
                    "enhanced_memory": True,
                    "timestamp": datetime.now().isoformat()
                })
            except Exception as e:
                logger.warning(f"Enhanced feedback stats failed: {e}")
        
        # Basic feedback stats
        basic_stats = self._get_basic_feedback_stats()
        
        return jsonify({
            "status": "success", 
            "stats": basic_stats,
            "enhanced_memory": False,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Feedback stats error: {e}")
        return jsonify({"error": str(e)}), 500

@feedback_bp.route('/recent', methods=['GET'])
def recent_feedback():
    """Get recent feedback entries"""
    try:
        limit = int(request.args.get('limit', 20))
        user_id = request.args.get('user_id')
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if enhanced_memory:
            try:
                # Get from enhanced memory
                recent = enhanced_memory.get_recent_feedback(limit=limit, user_id=user_id)
                return jsonify({
                    "status": "success",
                    "recent_feedback": recent,
                    "count": len(recent),
                    "enhanced_memory": True
                })
            except Exception as e:
                logger.warning(f"Enhanced recent feedback failed: {e}")
        
        # Basic recent feedback
        basic_recent = self._get_basic_recent_feedback(limit, user_id)
        
        return jsonify({
            "status": "success",
            "recent_feedback": basic_recent,
            "count": len(basic_recent),
            "enhanced_memory": False
        })
        
    except Exception as e:
        logger.error(f"Recent feedback error: {e}")
        return jsonify({"error": str(e)}), 500

def _store_basic_feedback(self, feedback_entry):
    """Store feedback in basic JSON file"""
    try:
        from pathlib import Path
        import json
        
        feedback_file = Path("feedback_log.json")
        feedback_data = {"entries": []}
        
        if feedback_file.exists():
            with open(feedback_file, 'r', encoding='utf-8') as f:
                feedback_data = json.load(f)
        
        if "entries" not in feedback_data:
            feedback_data["entries"] = []
        
        feedback_data["entries"].append(feedback_entry)
        
        # Keep only last 1000 entries
        feedback_data["entries"] = feedback_data["entries"][-1000:]
        
        with open(feedback_file, 'w', encoding='utf-8') as f:
            json.dump(feedback_data, f, indent=2, ensure_ascii=False)
            
        logger.info(f"Basic feedback stored: {feedback_entry['feedback']}")
        
    except Exception as e:
        logger.error(f"Basic feedback storage failed: {e}")

def _get_basic_feedback_stats(self):
    """Get basic feedback statistics"""
    try:
        from pathlib import Path
        import json
        
        feedback_file = Path("feedback_log.json")
        if not feedback_file.exists():
            return {"total": 0, "positive": 0, "negative": 0}
        
        with open(feedback_file, 'r', encoding='utf-8') as f:
            feedback_data = json.load(f)
        
        entries = feedback_data.get("entries", [])
        total = len(entries)
        positive = sum(1 for e in entries if e.get('feedback') == 'yes')
        negative = sum(1 for e in entries if e.get('feedback') == 'no')
        
        return {
            "total": total,
            "positive": positive,
            "negative": negative,
            "positive_rate": (positive / total * 100) if total > 0 else 0
        }
        
    except Exception as e:
        logger.error(f"Basic feedback stats failed: {e}")
        return {"error": str(e)}

def _get_basic_recent_feedback(self, limit, user_id):
    """Get basic recent feedback"""
    try:
        from pathlib import Path
        import json
        
        feedback_file = Path("feedback_log.json")
        if not feedback_file.exists():
            return []
        
        with open(feedback_file, 'r', encoding='utf-8') as f:
            feedback_data = json.load(f)
        
        entries = feedback_data.get("entries", [])
        
        # Filter by user_id if specified
        if user_id:
            entries = [e for e in entries if e.get('user_id') == user_id]
        
        return entries[-limit:] if entries else []
        
    except Exception as e:
        logger.error(f"Basic recent feedback failed: {e}")
        return []

# Attach helper methods to blueprint
feedback_bp._store_basic_feedback = _store_basic_feedback
feedback_bp._get_basic_feedback_stats = _get_basic_feedback_stats  
feedback_bp._get_basic_recent_feedback = _get_basic_recent_feedback
