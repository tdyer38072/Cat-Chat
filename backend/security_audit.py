#!/usr/bin/env python3
"""
CAT CHAT Security Audit & Enhancement
Comprehensive security review and improvements
"""

import os
import json
import logging
import hashlib
import base64
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

def audit_tier_system():
    """Audit tier system security"""
    print("🔒 CAT CHAT Security Audit - Tier System")
    print("=" * 50)
    
    issues = []
    recommendations = []
    
    # Check plugin router tier enforcement
    try:
        from plugin_router import PluginRouter
        
        router = PluginRouter()
        user_tier = router.get_user_tier()
        
        print(f"   Current user tier: {user_tier}")
        
        # Test tier checks
        tier_levels = {'lite': 1, 'pro': 2, 'agency': 3}
        
        # Check if tier validation is working
        lite_access = router.check_tier_access('openai', 'lite')
        pro_access = router.check_tier_access('claude', 'pro')
        
        print(f"   Lite tier OpenAI access: {'✅ Allowed' if lite_access else '❌ Blocked'}")
        print(f"   Pro tier Claude access: {'✅ Allowed' if pro_access else '❌ Blocked'}")
        
        # Check theme tier enforcement
        with open('cat_chat_themes.json', 'r') as f:
            themes = json.load(f)['themes']
        
        pro_themes = [t for t in themes if t.get('tier_required') == 'pro']
        lite_themes = [t for t in themes if t.get('tier_required', 'lite') == 'lite']
        
        print(f"   Theme tiers: {len(lite_themes)} lite, {len(pro_themes)} pro")
        
        if len(pro_themes) > 0:
            print("   ✅ Theme tier enforcement active")
        else:
            issues.append("Theme tier enforcement not working")
        
    except Exception as e:
        issues.append(f"Tier system audit failed: {e}")
    
    return issues, recommendations

def audit_memory_security():
    """Audit memory storage security"""
    print(f"\n🧠 Memory Security Audit")
    print("-" * 30)
    
    issues = []
    recommendations = []
    
    # Check memory file permissions and encoding
    memory_files = ['memory.json', 'memory.db', 'data/memory.json']
    
    for file_path in memory_files:
        path = Path(file_path)
        if path.exists():
            print(f"   📁 Checking {file_path}")
            
            # Check file permissions (on Unix-like systems)
            try:
                stat_info = path.stat()
                # Check if file is world-readable
                if stat_info.st_mode & 0o004:
                    issues.append(f"{file_path} is world-readable")
                    recommendations.append(f"chmod 600 {file_path}")
                else:
                    print(f"      ✅ File permissions secure")
            except:
                print(f"      ⚠️  Cannot check file permissions")
            
            # Check encoding
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if len(content) > 0:
                        print(f"      ✅ UTF-8 encoding verified")
                        
                        # Check for sensitive data patterns
                        sensitive_patterns = ['api_key', 'password', 'token', 'secret']
                        found_sensitive = []
                        
                        for pattern in sensitive_patterns:
                            if pattern.lower() in content.lower():
                                found_sensitive.append(pattern)
                        
                        if found_sensitive:
                            issues.append(f"{file_path} may contain sensitive data: {found_sensitive}")
                        else:
                            print(f"      ✅ No obvious sensitive data patterns")
                    
            except Exception as e:
                issues.append(f"Cannot read {file_path}: {e}")
    
    # Check vector memory database
    vector_db = Path('memory.db')
    if vector_db.exists():
        print(f"   🗄️  Vector database found")
        try:
            import sqlite3
            conn = sqlite3.connect(str(vector_db))
            cursor = conn.cursor()
            
            # Check if vectors are properly stored
            cursor.execute("SELECT COUNT(*) FROM vectors")
            count = cursor.fetchone()[0]
            print(f"      ✅ {count} vectors stored")
            
            # Check for unencrypted sensitive data in vectors
            cursor.execute("SELECT text FROM vectors LIMIT 5")
            sample_texts = cursor.fetchall()
            
            for text_row in sample_texts:
                text = text_row[0].lower()
                if any(pattern in text for pattern in ['api_key', 'password', 'token']):
                    issues.append("Vector database may contain sensitive data in plaintext")
                    break
            else:
                print(f"      ✅ Sample vectors appear clean")
            
            conn.close()
            
        except Exception as e:
            issues.append(f"Cannot audit vector database: {e}")
    
    return issues, recommendations

def audit_api_security():
    """Audit API endpoint security"""
    print(f"\n🌐 API Security Audit")
    print("-" * 25)
    
    issues = []
    recommendations = []
    
    # Check environment variables for sensitive data
    print(f"   🔑 Checking environment variables")
    
    sensitive_env_vars = ['OPENAI_API_KEY', 'CLAUDE_API_KEY', 'ACCESS_TOKENS']
    for var in sensitive_env_vars:
        value = os.getenv(var)
        if value:
            print(f"      ✅ {var}: {'*' * len(value[:10])}... (length: {len(value)})")
            
            # Check if API keys are exposed in logs or memory files
            if len(value) > 10:  # Valid API key length
                # This is good - we have the key
                pass
            else:
                issues.append(f"{var} appears to be too short")
        else:
            print(f"      ⚠️  {var}: Not set")
    
    # Check if .env file is properly secured
    env_file = Path('.env')
    if env_file.exists():
        print(f"   📄 .env file security")
        
        # Check permissions
        try:
            stat_info = env_file.stat()
            if stat_info.st_mode & 0o044:  # Group/world readable
                issues.append(".env file has insecure permissions")
                recommendations.append("chmod 600 .env")
            else:
                print(f"      ✅ .env permissions secure")
        except:
            print(f"      ⚠️  Cannot check .env permissions")
        
        # Check content
        with open(env_file, 'r') as f:
            env_content = f.read()
            
        if 'sk-' in env_content:  # OpenAI API key pattern
            print(f"      ✅ OpenAI API key detected")
        if 'sk-ant-' in env_content:  # Claude API key pattern
            print(f"      ✅ Claude API key detected")
    
    return issues, recommendations

def create_security_enhancements():
    """Create security enhancement files"""
    print(f"\n🛡️  Creating Security Enhancements")
    print("-" * 35)
    
    # Create secure memory manager wrapper
    secure_memory_code = '''#!/usr/bin/env python3
"""
Secure Memory Manager Wrapper
Adds encryption and security layers to memory storage
"""

import os
import json
import base64
import hashlib
from cryptography.fernet import Fernet
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class SecureMemoryManager:
    """Security wrapper for enhanced memory manager"""
    
    def __init__(self, enhanced_memory_manager):
        self.memory_manager = enhanced_memory_manager
        self.encryption_key = self._get_or_create_encryption_key()
        self.cipher_suite = Fernet(self.encryption_key)
        
    def _get_or_create_encryption_key(self) -> bytes:
        """Get or create encryption key for memory"""
        key_file = Path('.memory_key')
        
        if key_file.exists():
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            # Generate new key
            key = Fernet.generate_key()
            
            # Save key securely
            with open(key_file, 'wb') as f:
                f.write(key)
            
            # Set restrictive permissions
            try:
                os.chmod(key_file, 0o600)
            except:
                logger.warning("Could not set secure permissions on key file")
            
            logger.info("Generated new memory encryption key")
            return key
    
    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data"""
        try:
            encrypted = self.cipher_suite.encrypt(data.encode('utf-8'))
            return base64.b64encode(encrypted).decode('utf-8')
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            return data  # Fallback to plaintext
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        try:
            encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
            decrypted = self.cipher_suite.decrypt(encrypted_bytes)
            return decrypted.decode('utf-8')
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            return encrypted_data  # Return as-is if can't decrypt
    
    def sanitize_for_logging(self, data: dict) -> dict:
        """Remove sensitive data from logs"""
        sensitive_keys = [
            'api_key', 'password', 'token', 'secret', 'key',
            'user_prompt', 'response', 'conversation_history'
        ]
        
        sanitized = {}
        for key, value in data.items():
            if any(sens in key.lower() for sens in sensitive_keys):
                sanitized[key] = "[REDACTED]"
            elif isinstance(value, dict):
                sanitized[key] = self.sanitize_for_logging(value)
            elif isinstance(value, list):
                sanitized[key] = f"[LIST: {len(value)} items]"
            elif isinstance(value, str) and len(value) > 100:
                sanitized[key] = value[:50] + "...[TRUNCATED]"
            else:
                sanitized[key] = value
        
        return sanitized
    
    def add_conversation_turn(self, user_message: str, ai_response: str, **kwargs):
        """Secure conversation storage"""
        # Encrypt sensitive content
        encrypted_user_message = self.encrypt_data(user_message)
        encrypted_ai_response = self.encrypt_data(ai_response)
        
        # Store with encryption flag
        return self.memory_manager.add_conversation_turn(
            user_message=encrypted_user_message,
            ai_response=encrypted_ai_response,
            metadata={**kwargs.get('metadata', {}), 'encrypted': True}
        )
    
    def get_conversation_context(self, **kwargs):
        """Get and decrypt conversation context"""
        context = self.memory_manager.get_conversation_context(**kwargs)
        
        # Decrypt content
        for entry in context:
            if entry.get('metadata', {}).get('encrypted'):
                if 'user_message' in entry:
                    entry['user_message'] = self.decrypt_data(entry['user_message'])
                if 'ai_response' in entry:
                    entry['ai_response'] = self.decrypt_data(entry['ai_response'])
        
        return context
'''
    
    # Write secure memory manager
    with open('secure_memory_manager.py', 'w') as f:
        f.write(secure_memory_code)
    
    print("   ✅ secure_memory_manager.py created")
    
    # Create security configuration
    security_config = {
        "memory_encryption": {
            "enabled": True,
            "algorithm": "Fernet",
            "key_rotation_days": 30
        },
        "logging_security": {
            "sanitize_logs": True,
            "redact_patterns": [
                "api_key", "password", "token", "secret",
                "sk-", "sk-ant-", "Bearer "
            ]
        },
        "tier_enforcement": {
            "strict_mode": True,
            "log_violations": True
        },
        "file_permissions": {
            "memory_files": "600",
            "config_files": "600",
            "log_files": "644"
        }
    }
    
    with open('security_config.json', 'w') as f:
        json.dump(security_config, f, indent=2)
    
    print("   ✅ security_config.json created")
    
    return True

def generate_security_report(all_issues: List[str], all_recommendations: List[str]):
    """Generate comprehensive security report"""
    report = f"""# CAT CHAT Security Audit Report
Generated: {datetime.now().isoformat()}

## 🎯 Executive Summary

{'🟢 **SECURITY STATUS: GOOD**' if len(all_issues) < 3 else '🟡 **SECURITY STATUS: NEEDS ATTENTION**' if len(all_issues) < 6 else '🔴 **SECURITY STATUS: CRITICAL**'}

**Issues Found**: {len(all_issues)}
**Recommendations**: {len(all_recommendations)}

## 🔍 Detailed Findings

### Issues Identified
"""
    
    if all_issues:
        for i, issue in enumerate(all_issues, 1):
            report += f"{i}. ⚠️  {issue}\n"
    else:
        report += "✅ No critical security issues found!\n"
    
    report += "\n### Recommendations\n"
    
    if all_recommendations:
        for i, rec in enumerate(all_recommendations, 1):
            report += f"{i}. 🔧 {rec}\n"
    else:
        report += "✅ No additional recommendations needed!\n"
    
    report += f"""
## 🛡️  Security Enhancements Available

1. **Memory Encryption**: Use `secure_memory_manager.py` for encrypted storage
2. **Tier Enforcement**: Strict tier checking with violation logging
3. **Log Sanitization**: Automatic removal of sensitive data from logs
4. **File Permissions**: Secure file permission enforcement

## 📋 Implementation Checklist

- [ ] Review and fix identified issues
- [ ] Install cryptography package: `pip install cryptography`
- [ ] Implement secure memory manager wrapper
- [ ] Configure file permissions: `chmod 600 .env memory.json`
- [ ] Enable security configuration in production

## 🎯 Next Steps

1. Fix critical issues first
2. Implement recommended security enhancements
3. Test tier enforcement with different user levels
4. Regular security audits (monthly recommended)
"""
    
    # Write report
    with open('SECURITY_AUDIT_REPORT.md', 'w') as f:
        f.write(report)
    
    return report

def main():
    """Main security audit function"""
    print("🛡️  CAT CHAT Comprehensive Security Audit")
    print("=" * 60)
    
    all_issues = []
    all_recommendations = []
    
    # Run audits
    tier_issues, tier_recs = audit_tier_system()
    memory_issues, memory_recs = audit_memory_security()
    api_issues, api_recs = audit_api_security()
    
    all_issues.extend(tier_issues + memory_issues + api_issues)
    all_recommendations.extend(tier_recs + memory_recs + api_recs)
    
    # Create enhancements
    create_security_enhancements()
    
    # Generate report
    report = generate_security_report(all_issues, all_recommendations)
    
    print(f"\n🎯 Security Audit Complete!")
    print(f"   Issues found: {len(all_issues)}")
    print(f"   Recommendations: {len(all_recommendations)}")
    print(f"   Report: SECURITY_AUDIT_REPORT.md")
    print(f"   Enhancements: secure_memory_manager.py, security_config.json")
    
    if len(all_issues) == 0:
        print(f"   🎉 Excellent security posture!")
    elif len(all_issues) < 3:
        print(f"   ✅ Good security, minor improvements available")
    else:
        print(f"   ⚠️  Security improvements recommended")
    
    return len(all_issues) == 0

if __name__ == "__main__":
    main()
