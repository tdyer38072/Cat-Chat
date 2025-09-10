#!/usr/bin/env python3
"""
Security Routes Blueprint
Password protection and memory security endpoints
"""

from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
import logging

security_bp = Blueprint('security', __name__)
logger = logging.getLogger(__name__)

@security_bp.route('/unlock', methods=['POST'])
def unlock_memories():
    """Unlock user memories with password"""
    try:
        data = request.get_json() or {}
        password = data.get('password', '').strip()
        user_id = data.get('user_id', 'default')
        
        if not password:
            return jsonify({"error": "Password required"}), 400
        
        # Get memory service
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        if not enhanced_memory:
            return jsonify({"error": "Memory service not available"}), 503
        
        # Try to unlock
        success = enhanced_memory.unlock_memories(password)
        
        if success:
            return jsonify({
                "status": "unlocked",
                "message": "🔓 Your memories are now accessible",
                "user_id": user_id,
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({
                "error": "unlock_failed", 
                "message": "❌ Invalid password or setup required",
                "user_id": user_id
            }), 401
            
    except Exception as e:
        logger.error(f"Memory unlock error: {e}")
        return jsonify({
            "error": "unlock_error",
            "message": "Failed to unlock memories"
        }), 500

@security_bp.route('/lock', methods=['POST'])
def lock_memories():
    """Lock user memories"""
    try:
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        if not enhanced_memory:
            return jsonify({"error": "Memory service not available"}), 503
        
        enhanced_memory.lock_memories()
        
        return jsonify({
            "status": "locked",
            "message": "🔒 Your memories are now secured",
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Memory lock error: {e}")
        return jsonify({"error": str(e)}), 500

@security_bp.route('/setup', methods=['POST'])
def setup_password_protection():
    """Setup password protection for first time"""
    try:
        data = request.get_json() or {}
        password = data.get('password', '').strip()
        confirm_password = data.get('confirm_password', '').strip()
        user_id = data.get('user_id', 'default')
        
        if not password:
            return jsonify({"error": "Password required"}), 400
        
        if len(password) < 8:
            return jsonify({"error": "Password must be at least 8 characters long"}), 400
        
        if password != confirm_password:
            return jsonify({"error": "Passwords don't match"}), 400
        
        # Get memory service
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        if not enhanced_memory:
            return jsonify({"error": "Memory service not available"}), 503
        
        # Setup password protection
        success = enhanced_memory.setup_password_protection(password)
        
        if success:
            return jsonify({
                "status": "setup_complete",
                "message": "🛡️ Password protection is now active",
                "user_id": user_id,
                "security_features": [
                    "All conversations are encrypted",
                    "Auto-lock after inactivity", 
                    "Device theft protection",
                    "Encrypted backups available"
                ]
            })
        else:
            return jsonify({
                "error": "setup_failed",
                "message": "Failed to setup password protection"
            }), 500
            
    except Exception as e:
        logger.error(f"Password setup error: {e}")
        return jsonify({"error": str(e)}), 500

@security_bp.route('/status')
def security_status():
    """Get security status"""
    try:
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        if not enhanced_memory:
            return jsonify({
                "password_protected": False,
                "unlocked": False,
                "error": "Memory service not available"
            })
        
        status = enhanced_memory.get_security_status()
        
        return jsonify({
            **status,
            "timestamp": datetime.now().isoformat(),
            "recommendations": [
                "Use a strong, unique password" if status.get('password_protected') else "Setup password protection for security",
                "Enable auto-lock for added security",
                "Create encrypted backups regularly"
            ]
        })
        
    except Exception as e:
        logger.error(f"Security status error: {e}")
        return jsonify({"error": str(e)}), 500

@security_bp.route('/backup', methods=['POST'])
def create_backup():
    """Create encrypted backup of memories"""
    try:
        data = request.get_json() or {}
        backup_name = data.get('backup_name', f"memories_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        password = data.get('password', '')
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        if not enhanced_memory:
            return jsonify({"error": "Memory service not available"}), 503
        
        from pathlib import Path
        backup_path = Path(f"backups/{backup_name}.json")
        backup_path.parent.mkdir(exist_ok=True)
        
        success = enhanced_memory.export_backup(backup_path, password if password else None)
        
        if success:
            return jsonify({
                "status": "backup_created",
                "message": "✅ Encrypted backup created successfully",
                "backup_file": str(backup_path),
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({
                "error": "backup_failed",
                "message": "Failed to create backup"
            }), 500
            
    except Exception as e:
        logger.error(f"Backup creation error: {e}")
        return jsonify({"error": str(e)}), 500

@security_bp.route('/restore', methods=['POST'])  
def restore_backup():
    """Restore from encrypted backup"""
    try:
        data = request.get_json() or {}
        backup_file = data.get('backup_file', '')
        password = data.get('password', '')
        
        if not backup_file:
            return jsonify({"error": "Backup file path required"}), 400
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        if not enhanced_memory:
            return jsonify({"error": "Memory service not available"}), 503
        
        from pathlib import Path
        backup_path = Path(backup_file)
        
        if not backup_path.exists():
            return jsonify({"error": "Backup file not found"}), 404
        
        success = enhanced_memory.import_backup(backup_path, password if password else None)
        
        if success:
            return jsonify({
                "status": "restore_complete",
                "message": "✅ Memories restored from backup",
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({
                "error": "restore_failed", 
                "message": "Failed to restore from backup"
            }), 500
            
    except Exception as e:
        logger.error(f"Backup restore error: {e}")
        return jsonify({"error": str(e)}), 500
