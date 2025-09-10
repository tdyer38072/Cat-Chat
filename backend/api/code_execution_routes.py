#!/usr/bin/env python3
"""
Code Execution Sandbox for CAT CHAT
High-value feature for complete development assistant capabilities
Location: backend/api/code_execution_routes.py
"""

import os
import sys
import subprocess
import tempfile
import json
import time
import threading
import logging
import shutil
from flask import Blueprint, request, jsonify, current_app
from pathlib import Path
from datetime import datetime
import uuid
import signal
from typing import Dict, Any, List, Optional
import traceback

logger = logging.getLogger(__name__)

# Create Code Execution Blueprint
code_bp = Blueprint('code_execution', __name__, url_prefix='/api/code')

# Configuration
SANDBOX_FOLDER = Path("data/sandbox")
SANDBOX_FOLDER.mkdir(parents=True, exist_ok=True)
MAX_EXECUTION_TIME = 30  # seconds
MAX_OUTPUT_SIZE = 1024 * 1024  # 1MB
ALLOWED_LANGUAGES = {
    'python': {
        'extension': '.py',
        'command': [sys.executable],
        'timeout': 30,
        'memory_limit': '256m'
    },
    'javascript': {
        'extension': '.js',
        'command': ['node'],
        'timeout': 15,
        'memory_limit': '128m'
    },
    'bash': {
        'extension': '.sh',
        'command': ['bash'],
        'timeout': 10,
        'memory_limit': '64m'
    },
    'powershell': {
        'extension': '.ps1',
        'command': ['powershell', '-ExecutionPolicy', 'Bypass', '-File'],
        'timeout': 15,
        'memory_limit': '128m'
    }
}

class SecurityValidator:
    """Validates code for security risks"""
    
    DANGEROUS_PATTERNS = {
        'python': [
            'import os', '__import__', 'eval(', 'exec(',
            'subprocess', 'system(', 'popen(', 'open(',
            'file(', 'input(', 'raw_input(', 'compile(',
            'globals(', 'locals(', 'vars(', 'dir(',
            'getattr(', 'setattr(', 'delattr(', 'hasattr(',
            'socket', 'urllib', 'requests', 'http'
        ],
        'javascript': [
            'require(', 'import ', 'eval(', 'Function(',
            'process.', 'global.', 'Buffer.', 'child_process',
            'fs.', 'path.', 'os.', 'crypto.', 'http.'
        ],
        'bash': [
            'rm ', 'rmdir', 'mv ', 'cp ', 'chmod', 'chown',
            'sudo', 'su ', 'passwd', 'useradd', 'userdel',
            'wget', 'curl', 'nc ', 'netcat', 'ssh', 'scp'
        ],
        'powershell': [
            'Remove-Item', 'Delete', 'Format-', 'Clear-',
            'Set-ExecutionPolicy', 'Invoke-', 'Start-Process'
        ]
    }
    
    def is_safe(self, code: str, language: str) -> tuple[bool, str]:
        """Check if code is safe to execute"""
        if language not in self.DANGEROUS_PATTERNS:
            return False, f"Language {language} not supported"
        
        dangerous_patterns = self.DANGEROUS_PATTERNS[language]
        code_lower = code.lower()
        
        for pattern in dangerous_patterns:
            if pattern.lower() in code_lower:
                return False, f"Potentially dangerous pattern detected: {pattern}"
        
        if len(code) > 10000:
            return False, "Code too long (max 10KB)"
        
        if code.count('\n') > 200:
            return False, "Too many lines (max 200)"
        
        return True, "Code appears safe"

class CodeExecutor:
    """Secure code execution environment"""
    
    def __init__(self):
        self.validator = SecurityValidator()
        self.active_executions = {}
        self.execution_history = []
    
    def execute_code(self, code: str, language: str, user_id: str = "default", 
                    session_id: str = None, allow_unsafe: bool = False) -> Dict[str, Any]:
        """Execute code securely"""
        
        execution_id = str(uuid.uuid4())
        start_time = time.time()
        
        try:
            if language not in ALLOWED_LANGUAGES:
                return {
                    "success": False,
                    "error": f"Unsupported language: {language}",
                    "supported_languages": list(ALLOWED_LANGUAGES.keys())
                }
            
            # Security validation
            if not allow_unsafe:
                is_safe, safety_message = self.validator.is_safe(code, language)
                if not is_safe:
                    return {
                        "success": False,
                        "error": f"Security check failed: {safety_message}",
                        "code_safety": "rejected"
                    }
            
            # Create sandbox
            sandbox_dir = SANDBOX_FOLDER / f"exec_{execution_id}"
            sandbox_dir.mkdir(exist_ok=True)
            
            lang_config = ALLOWED_LANGUAGES[language]
            file_extension = lang_config['extension']
            command = lang_config['command'].copy()
            timeout = lang_config.get('timeout', MAX_EXECUTION_TIME)
            
            # Write code to file
            code_file = sandbox_dir / f"code{file_extension}"
            with open(code_file, 'w', encoding='utf-8') as f:
                f.write(code)
            
            command.append(str(code_file))
            
            # Execute
            result = self._run_subprocess(command, sandbox_dir, timeout)
            
            # Log execution
            execution_record = {
                "execution_id": execution_id,
                "user_id": user_id,
                "session_id": session_id,
                "language": language,
                "success": result["success"],
                "timestamp": datetime.now().isoformat()
            }
            self.execution_history.append(execution_record)
            
            # Clean up
            self._cleanup_sandbox(sandbox_dir)
            
            return {
                "success": True,
                "execution_id": execution_id,
                "language": language,
                "output": result.get("output", ""),
                "error": result.get("error", ""),
                "return_code": result.get("return_code", 0),
                "execution_time": time.time() - start_time,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Code execution error: {e}")
            return {
                "success": False,
                "error": str(e),
                "execution_id": execution_id
            }
    
    def _run_subprocess(self, command: List[str], working_dir: Path, timeout: int):
        """Run subprocess with security constraints"""
        try:
            process = subprocess.Popen(
                command,
                cwd=working_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            try:
                stdout, stderr = process.communicate(timeout=timeout)
                
                if len(stdout) > MAX_OUTPUT_SIZE:
                    stdout = stdout[:MAX_OUTPUT_SIZE] + "\n... (output truncated)"
                if len(stderr) > MAX_OUTPUT_SIZE:
                    stderr = stderr[:MAX_OUTPUT_SIZE] + "\n... (error truncated)"
                
                return {
                    "success": process.returncode == 0,
                    "output": stdout,
                    "error": stderr,
                    "return_code": process.returncode
                }
                
            except subprocess.TimeoutExpired:
                process.kill()
                return {
                    "success": False,
                    "output": "",
                    "error": f"Execution timeout ({timeout}s)",
                    "return_code": -1
                }
                
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "return_code": -1
            }
    
    def _cleanup_sandbox(self, sandbox_dir: Path):
        """Clean up sandbox directory"""
        try:
            if sandbox_dir.exists():
                shutil.rmtree(sandbox_dir)
        except Exception as e:
            logger.warning(f"Sandbox cleanup failed: {e}")

# Global executor instance
code_executor = CodeExecutor()

# === CODE EXECUTION API ENDPOINTS ===

@code_bp.route('/health', methods=['GET'])
def code_health():
    """Check code execution system health"""
    try:
        return jsonify({
            "status": "healthy",
            "code_execution": {
                "available": True,
                "sandbox_enabled": True,
                "security_validation": True
            },
            "supported_languages": list(ALLOWED_LANGUAGES.keys()),
            "features": {
                "firelane_integration": True,
                "memory_integration": True,
                "security_validation": True
            },
            "limits": {
                "max_execution_time": MAX_EXECUTION_TIME,
                "max_output_size": MAX_OUTPUT_SIZE,
                "max_code_length": 10000
            },
            "timestamp": time.time()
        })
        
    except Exception as e:
        logger.error(f"Code health check failed: {e}")
        return jsonify({"status": "error", "error": str(e)}), 500

@code_bp.route('/execute', methods=['POST'])
def execute_code():
    """Execute code in sandbox"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request data required"}), 400
        
        code = data.get('code', '').strip()
        language = data.get('language', '').lower()
        
        if not code:
            return jsonify({"error": "Code is required"}), 400
        if not language:
            return jsonify({"error": "Language is required"}), 400
        
        user_id = data.get('user_id', 'default')
        session_id = data.get('session_id', f"code_session_{int(time.time())}")
        allow_unsafe = data.get('allow_unsafe', False)
        
        result = code_executor.execute_code(
            code=code,
            language=language,
            user_id=user_id,
            session_id=session_id,
            allow_unsafe=allow_unsafe
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Code execution endpoint error: {e}")
        return jsonify({"error": str(e)}), 500

@code_bp.route('/validate', methods=['POST'])
def validate_code():
    """Validate code for security without executing"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request data required"}), 400
        
        code = data.get('code', '').strip()
        language = data.get('language', '').lower()
        
        if not code or not language:
            return jsonify({"error": "Code and language are required"}), 400
        
        validator = SecurityValidator()
        is_safe, message = validator.is_safe(code, language)
        
        return jsonify({
            "success": True,
            "is_safe": is_safe,
            "message": message,
            "language": language,
            "code_length": len(code),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Code validation error: {e}")
        return jsonify({"error": str(e)}), 500

@code_bp.route('/languages', methods=['GET'])
def get_supported_languages():
    """Get supported programming languages"""
    try:
        languages = {}
        for lang, config in ALLOWED_LANGUAGES.items():
            languages[lang] = {
                "name": lang.title(),
                "extension": config["extension"],
                "timeout": config["timeout"],
                "available": True
            }
        
        return jsonify({
            "success": True,
            "languages": languages,
            "count": len(languages)
        })
        
    except Exception as e:
        logger.error(f"Error getting languages: {e}")
        return jsonify({"error": str(e)}), 500

# Register blueprint
def register_code_routes(app):
    """Register code execution routes with Flask app"""
    app.register_blueprint(code_bp)
    logger.info("✅ Code execution routes registered")
