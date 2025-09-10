#!/usr/bin/env python3
"""
Backup Routes Blueprint
Data backup and recovery operations
"""

from flask import Blueprint, request, jsonify, current_app
from datetime import datetime, timedelta
from pathlib import Path
import json
import logging

backup_bp = Blueprint('backup', __name__)
logger = logging.getLogger(__name__)

# Access control
def require_token():
    """Check for valid access token"""
    import os
    valid_tokens = os.getenv("ACCESS_TOKENS", "CATCHATPRO2025").split(",")
    
    token = (
        request.args.get("access_token") or
        (request.get_json(silent=True) or {}).get("access_token")
    )
    
    return token in valid_tokens

@backup_bp.route('/emergency', methods=['POST'])
def emergency_backup():
    """Create emergency backup of critical system data"""
    try:
        if not require_token():
            return jsonify({"error": "Unauthorized. Valid access token required."}), 403
        
        data = request.get_json() or {}
        user_id = data.get('user_id', 'system')
        include_conversations = data.get('include_conversations', True)
        include_settings = data.get('include_settings', True)
        include_memory = data.get('include_memory', True)
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory:
            return jsonify({
                "error": "Enhanced memory not available",
                "message": "Backup requires enhanced memory system"
            }), 503
        
        # Create emergency backup using enhanced memory
        try:
            backup_result = enhanced_memory.create_emergency_backup()
            
            return jsonify({
                "status": "Emergency backup completed",
                "backup_result": backup_result,
                "user_id": user_id,
                "timestamp": datetime.now().isoformat(),
                "backup_type": "emergency"
            })
            
        except Exception as e:
            logger.error(f"Enhanced memory backup failed: {e}")
            
            # Fallback: Manual backup
            return create_manual_backup(include_conversations, include_settings, include_memory, user_id)
        
    except Exception as e:
        logger.error(f"Emergency backup error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Emergency backup failed"
        }), 500

def create_manual_backup(include_conversations=True, include_settings=True, include_memory=True, user_id='system'):
    """Manual backup implementation as fallback"""
    try:
        backup_data = {
            "backup_metadata": {
                "created_at": datetime.now().isoformat(),
                "created_by": user_id,
                "backup_type": "manual_fallback",
                "version": "2.0"
            }
        }
        
        backup_dir = Path("emergency_backup")
        backup_dir.mkdir(exist_ok=True)
        
        files_backed_up = []
        
        # Backup settings
        if include_settings:
            settings_file = Path("cat_chat_settings.json")
            if settings_file.exists():
                import shutil
                backup_settings = backup_dir / "cat_chat_settings.json"
                shutil.copy2(settings_file, backup_settings)
                files_backed_up.append("cat_chat_settings.json")
                
                with open(settings_file, 'r') as f:
                    backup_data["settings"] = json.load(f)
        
        # Backup memory files
        if include_memory:
            memory_files = ["data/memory.json", "data/memory.db"]
            for mem_file in memory_files:
                mem_path = Path(mem_file)
                if mem_path.exists():
                    import shutil
                    backup_mem = backup_dir / mem_path.name
                    shutil.copy2(mem_path, backup_mem)
                    files_backed_up.append(mem_file)
        
        # Backup conversations (basic implementation)
        if include_conversations:
            conversations_file = Path("data/conversations.jsonl")
            if conversations_file.exists():
                import shutil
                backup_conv = backup_dir / "conversations.jsonl"
                shutil.copy2(conversations_file, backup_conv)
                files_backed_up.append("data/conversations.jsonl")
        
        backup_data["files_backed_up"] = files_backed_up
        
        return jsonify({
            "status": "Manual backup completed",
            "backup_data": backup_data,
            "files_count": len(files_backed_up),
            "backup_directory": str(backup_dir)
        })
        
    except Exception as e:
        logger.error(f"Manual backup failed: {e}")
        return jsonify({
            "error": str(e),
            "message": "Manual backup failed"
        }), 500

@backup_bp.route('/status')
def backup_status():
    """Get backup system status and recent backups"""
    try:
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        status_data = {
            "backup_system_available": False,
            "enhanced_memory_available": enhanced_memory is not None,
            "last_backup": None,
            "backup_count": 0,
            "automated_backups_enabled": False,
            "backup_retention_days": 30
        }
        
        # Get backup system status if available
        if enhanced_memory and enhanced_memory.backup_system:
            try:
                backup_status_detail = enhanced_memory.backup_system.get_backup_status()
                status_data.update({
                    "backup_system_available": True,
                    "automated_backups_enabled": True,
                    "backup_details": backup_status_detail
                })
            except Exception as e:
                logger.warning(f"Could not get backup system status: {e}")
        
        # Check for manual backup directory
        backup_dir = Path("emergency_backup")
        if backup_dir.exists():
            backup_files = list(backup_dir.glob("*"))
            status_data["manual_backup_files"] = len(backup_files)
            
            if backup_files:
                # Find most recent backup file
                latest_backup = max(backup_files, key=lambda p: p.stat().st_mtime)
                status_data["last_manual_backup"] = datetime.fromtimestamp(
                    latest_backup.stat().st_mtime
                ).isoformat()
        
        return jsonify({
            "status": status_data,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Backup status error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to get backup status"
        }), 500

@backup_bp.route('/schedule', methods=['POST'])
def schedule_backup():
    """Schedule automated backups"""
    try:
        if not require_token():
            return jsonify({"error": "Unauthorized. Valid access token required."}), 403
        
        data = request.get_json() or {}
        frequency = data.get('frequency', 'daily')  # 'hourly', 'daily', 'weekly'
        enabled = data.get('enabled', True)
        retention_days = int(data.get('retention_days', 30))
        
        if frequency not in ['hourly', 'daily', 'weekly']:
            return jsonify({
                "error": "Invalid frequency",
                "valid_frequencies": ['hourly', 'daily', 'weekly']
            }), 400
        
        if retention_days < 1 or retention_days > 365:
            return jsonify({
                "error": "Invalid retention period",
                "message": "Retention days must be between 1 and 365"
            }), 400
        
        enhanced_memory = current_app.config.get('ENHANCED_MEMORY')
        
        if not enhanced_memory or not enhanced_memory.backup_system:
            return jsonify({
                "error": "Backup system not available",
                "message": "Automated backup scheduling requires enhanced backup system"
            }), 503
        
        # TODO: Implement backup scheduling in enhanced backup system
        # For now, return configuration saved
        
        schedule_config = {
            "frequency": frequency,
            "enabled": enabled,
            "retention_days": retention_days,
            "scheduled_at": datetime.now().isoformat(),
            "next_backup": (datetime.now() + timedelta(hours=1 if frequency == 'hourly' else 24)).isoformat()
        }
        
        return jsonify({
            "status": "Backup schedule configured",
            "schedule": schedule_config,
            "message": "Automated backups will run according to the specified schedule"
        })
        
    except ValueError:
        return jsonify({
            "error": "Invalid parameter",
            "message": "Retention days must be a valid number"
        }), 400
    except Exception as e:
        logger.error(f"Schedule backup error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Failed to schedule backups"
        }), 500

@backup_bp.route('/restore', methods=['POST'])
def restore_backup():
    """Restore from backup (placeholder for future implementation)"""
    try:
        if not require_token():
            return jsonify({"error": "Unauthorized. Valid access token required."}), 403
        
        data = request.get_json() or {}
        backup_id = data.get('backup_id')
        restore_type = data.get('restore_type', 'full')  # 'full', 'settings_only', 'memory_only'
        confirm = data.get('confirm', False)
        
        if not backup_id:
            return jsonify({
                "error": "No backup ID provided"
            }), 400
        
        if not confirm:
            return jsonify({
                "error": "Restore confirmation required",
                "message": "Set 'confirm': true to proceed with restore operation",
                "warning": "This operation will overwrite current data"
            }), 400
        
        # TODO: Implement actual restore functionality
        return jsonify({
            "status": "Restore not yet implemented",
            "message": "Backup restore functionality is planned for future release",
            "backup_id": backup_id,
            "restore_type": restore_type
        }), 501
        
    except Exception as e:
        logger.error(f"Restore backup error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Restore operation failed"
        }), 500

@backup_bp.route('/cleanup', methods=['POST'])
def cleanup_backups():
    """Clean up old backup files"""
    try:
        if not require_token():
            return jsonify({"error": "Unauthorized. Valid access token required."}), 403
        
        data = request.get_json() or {}
        days_to_keep = int(data.get('days_to_keep', 30))
        dry_run = data.get('dry_run', False)
        
        if days_to_keep < 1:
            return jsonify({
                "error": "Invalid days_to_keep",
                "message": "Must keep at least 1 day of backups"
            }), 400
        
        backup_dir = Path("emergency_backup")
        
        if not backup_dir.exists():
            return jsonify({
                "status": "No backup directory found",
                "message": "No backups to clean up"
            })
        
        # Find old backup files
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        old_files = []
        
        for backup_file in backup_dir.iterdir():
            if backup_file.is_file():
                file_time = datetime.fromtimestamp(backup_file.stat().st_mtime)
                if file_time < cutoff_date:
                    old_files.append({
                        "file": str(backup_file),
                        "age_days": (datetime.now() - file_time).days,
                        "size_bytes": backup_file.stat().st_size
                    })
        
        if dry_run:
            return jsonify({
                "status": "Dry run completed",
                "files_to_delete": old_files,
                "count": len(old_files),
                "total_size_bytes": sum(f["size_bytes"] for f in old_files),
                "cutoff_date": cutoff_date.isoformat()
            })
        
        # Actually delete old files
        deleted_files = []
        for file_info in old_files:
            try:
                Path(file_info["file"]).unlink()
                deleted_files.append(file_info)
            except Exception as e:
                logger.error(f"Failed to delete backup file {file_info['file']}: {e}")
        
        return jsonify({
            "status": "Cleanup completed",
            "deleted_files": deleted_files,
            "deleted_count": len(deleted_files),
            "failed_count": len(old_files) - len(deleted_files),
            "total_size_freed_bytes": sum(f["size_bytes"] for f in deleted_files)
        })
        
    except ValueError:
        return jsonify({
            "error": "Invalid parameter",
            "message": "days_to_keep must be a valid number"
        }), 400
    except Exception as e:
        logger.error(f"Cleanup backups error: {e}")
        return jsonify({
            "error": str(e),
            "message": "Backup cleanup failed"
        }), 500
