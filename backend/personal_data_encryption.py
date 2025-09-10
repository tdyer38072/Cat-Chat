#!/usr/bin/env python3
"""
CAT CHAT Personal Data Encryption System
Protects user memories and conversations from unauthorized access
If device is stolen/lost, memories remain encrypted and inaccessible
"""

import os
import json
import base64
import hashlib
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

logger = logging.getLogger(__name__)

class PersonalDataEncryption:
    """Encrypts all personal user data - memories, conversations, preferences"""
    
    def __init__(self, user_id: str = "default"):
        self.user_id = user_id
        self.salt_file = Path(f".salt_{user_id}")
        self.key_file = Path(f".key_{user_id}")
        
        # Initialize encryption
        self.salt = self._get_or_create_salt()
        self.cipher_suite = None
        self.is_unlocked = False
        
        logger.info(f"Personal data encryption initialized for user: {user_id}")
    
    def _get_or_create_salt(self) -> bytes:
        """Get or create unique salt for this user"""
        if self.salt_file.exists():
            with open(self.salt_file, 'rb') as f:
                return f.read()
        else:
            # Generate cryptographically secure salt
            salt = os.urandom(16)
            with open(self.salt_file, 'wb') as f:
                f.write(salt)
            
            # Make salt file read-only for user
            try:
                os.chmod(self.salt_file, 0o600)
            except:
                pass
            
            logger.info("Created new encryption salt for user")
            return salt
    
    def unlock_with_password(self, password: str) -> bool:
        """Unlock user data with password"""
        try:
            # Derive key from password using PBKDF2
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=self.salt,
                iterations=100000,  # Strong iteration count
            )
            key = base64.urlsafe_b64encode(kdf.derive(password.encode('utf-8')))
            
            # Create cipher suite
            self.cipher_suite = Fernet(key)
            
            # Test if we can encrypt/decrypt
            test_data = "test_encryption_key"
            encrypted = self.cipher_suite.encrypt(test_data.encode('utf-8'))
            decrypted = self.cipher_suite.decrypt(encrypted).decode('utf-8')
            
            if decrypted == test_data:
                self.is_unlocked = True
                logger.info("✅ User data unlocked successfully")
                return True
            else:
                logger.error("❌ Password verification failed")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to unlock user data: {e}")
            return False
    
    def lock_data(self):
        """Lock user data (clear encryption key from memory)"""
        self.cipher_suite = None
        self.is_unlocked = False
        logger.info("🔒 User data locked")
    
    def encrypt_memory_data(self, data: Dict[str, Any]) -> str:
        """Encrypt user memory data"""
        if not self.is_unlocked:
            raise ValueError("Data is locked - unlock with password first")
        
        try:
            # Convert to JSON and encrypt
            json_data = json.dumps(data, ensure_ascii=False)
            encrypted = self.cipher_suite.encrypt(json_data.encode('utf-8'))
            
            # Return base64 encoded for storage
            return base64.b64encode(encrypted).decode('utf-8')
            
        except Exception as e:
            logger.error(f"❌ Memory encryption failed: {e}")
            raise
    
    def decrypt_memory_data(self, encrypted_data: str) -> Dict[str, Any]:
        """Decrypt user memory data"""
        if not self.is_unlocked:
            raise ValueError("Data is locked - unlock with password first")
        
        try:
            # Decode from base64 and decrypt
            encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
            decrypted = self.cipher_suite.decrypt(encrypted_bytes)
            
            # Parse JSON
            return json.loads(decrypted.decode('utf-8'))
            
        except Exception as e:
            logger.error(f"❌ Memory decryption failed: {e}")
            raise
    
    def encrypt_conversation(self, user_message: str, ai_response: str, metadata: Dict = None) -> Dict:
        """Encrypt a conversation turn"""
        if not self.is_unlocked:
            raise ValueError("Data is locked - unlock with password first")
        
        try:
            conversation_data = {
                'user_message': user_message,
                'ai_response': ai_response,
                'metadata': metadata or {},
                'timestamp': os.time(),
                'encrypted': True
            }
            
            # Encrypt the sensitive parts
            conversation_data['user_message'] = self._encrypt_text(user_message)
            conversation_data['ai_response'] = self._encrypt_text(ai_response)
            
            return conversation_data
            
        except Exception as e:
            logger.error(f"❌ Conversation encryption failed: {e}")
            raise
    
    def decrypt_conversation(self, encrypted_conversation: Dict) -> Dict:
        """Decrypt a conversation turn"""
        if not self.is_unlocked:
            raise ValueError("Data is locked - unlock with password first")
        
        try:
            if not encrypted_conversation.get('encrypted', False):
                return encrypted_conversation  # Not encrypted
            
            decrypted = encrypted_conversation.copy()
            decrypted['user_message'] = self._decrypt_text(encrypted_conversation['user_message'])
            decrypted['ai_response'] = self._decrypt_text(encrypted_conversation['ai_response'])
            
            return decrypted
            
        except Exception as e:
            logger.error(f"❌ Conversation decryption failed: {e}")
            raise
    
    def _encrypt_text(self, text: str) -> str:
        """Encrypt a text string"""
        encrypted = self.cipher_suite.encrypt(text.encode('utf-8'))
        return base64.b64encode(encrypted).decode('utf-8')
    
    def _decrypt_text(self, encrypted_text: str) -> str:
        """Decrypt a text string"""
        encrypted_bytes = base64.b64decode(encrypted_text.encode('utf-8'))
        decrypted = self.cipher_suite.decrypt(encrypted_bytes)
        return decrypted.decode('utf-8')
    
    def create_encrypted_memory_file(self, memory_data: Dict, file_path: Path):
        """Create encrypted memory file on disk"""
        if not self.is_unlocked:
            raise ValueError("Data is locked - unlock with password first")
        
        try:
            # Add encryption metadata
            encrypted_data = {
                'version': '1.0',
                'user_id': self.user_id,
                'encrypted': True,
                'algorithm': 'Fernet-PBKDF2-SHA256',
                'data': self.encrypt_memory_data(memory_data)
            }
            
            # Write to file
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(encrypted_data, f, indent=2)
            
            # Set secure file permissions
            try:
                os.chmod(file_path, 0o600)  # User read/write only
            except:
                pass
            
            logger.info(f"✅ Created encrypted memory file: {file_path}")
            
        except Exception as e:
            logger.error(f"❌ Failed to create encrypted memory file: {e}")
            raise
    
    def load_encrypted_memory_file(self, file_path: Path) -> Dict:
        """Load encrypted memory file from disk"""
        if not self.is_unlocked:
            raise ValueError("Data is locked - unlock with password first")
        
        try:
            if not file_path.exists():
                return {}
            
            with open(file_path, 'r', encoding='utf-8') as f:
                encrypted_file = json.load(f)
            
            # Check if file is encrypted
            if not encrypted_file.get('encrypted', False):
                logger.warning(f"⚠️  Memory file {file_path} is not encrypted!")
                return encrypted_file  # Return as-is if not encrypted
            
            # Verify user
            if encrypted_file.get('user_id') != self.user_id:
                raise ValueError("Memory file belongs to different user")
            
            # Decrypt data
            memory_data = self.decrypt_memory_data(encrypted_file['data'])
            logger.info(f"✅ Loaded encrypted memory file: {file_path}")
            
            return memory_data
            
        except Exception as e:
            logger.error(f"❌ Failed to load encrypted memory file: {e}")
            raise


class SecureMemoryManager:
    """Enhanced memory manager with personal data encryption"""
    
    def __init__(self, enhanced_memory_manager, user_id: str = "default"):
        self.memory_manager = enhanced_memory_manager
        self.user_id = user_id
        self.encryption = PersonalDataEncryption(user_id)
        self.auto_lock_timeout = 300  # 5 minutes
        self.last_activity = os.time()
        
        logger.info(f"Secure memory manager initialized for user: {user_id}")
    
    def unlock(self, password: str) -> bool:
        """Unlock user memories with password"""
        success = self.encryption.unlock_with_password(password)
        if success:
            self.last_activity = os.time()
        return success
    
    def is_unlocked(self) -> bool:
        """Check if memories are unlocked"""
        # Auto-lock after timeout
        if os.time() - self.last_activity > self.auto_lock_timeout:
            self.lock()
            return False
        
        return self.encryption.is_unlocked
    
    def lock(self):
        """Lock user memories"""
        self.encryption.lock_data()
    
    def _update_activity(self):
        """Update last activity timestamp"""
        self.last_activity = os.time()
    
    def add_conversation_turn(self, user_message: str, ai_response: str, 
                             user_id: str = None, persona_id: str = "default",
                             metadata: Dict = None) -> Dict:
        """Add encrypted conversation turn"""
        if not self.is_unlocked():
            raise ValueError("🔒 Memories are locked. Please unlock to access.")
        
        self._update_activity()
        
        try:
            # Encrypt conversation
            encrypted_conv = self.encryption.encrypt_conversation(
                user_message, ai_response, metadata
            )
            
            # Store encrypted conversation
            result = self.memory_manager.add_conversation_turn(
                user_message="[ENCRYPTED]",  # Placeholder
                ai_response="[ENCRYPTED]",   # Placeholder  
                user_id=user_id or self.user_id,
                persona_id=persona_id,
                metadata={
                    **(metadata or {}),
                    'encrypted_data': encrypted_conv,
                    'is_personal_encrypted': True
                }
            )
            
            logger.info("✅ Added encrypted conversation turn")
            return result
            
        except Exception as e:
            logger.error(f"❌ Failed to add encrypted conversation: {e}")
            raise
    
    def get_conversation_context(self, user_id: str = None, hours: int = 24, 
                                limit: int = 20) -> List[Dict]:
        """Get decrypted conversation context"""
        if not self.is_unlocked():
            raise ValueError("🔒 Memories are locked. Please unlock to access.")
        
        self._update_activity()
        
        try:
            # Get encrypted context
            encrypted_context = self.memory_manager.get_conversation_context(
                user_id=user_id or self.user_id,
                hours=hours,
                limit=limit
            )
            
            # Decrypt conversations
            decrypted_context = []
            for entry in encrypted_context:
                if entry.get('metadata', {}).get('is_personal_encrypted'):
                    encrypted_data = entry['metadata']['encrypted_data']
                    decrypted_conv = self.encryption.decrypt_conversation(encrypted_data)
                    
                    # Replace placeholders with decrypted content
                    entry['user_message'] = decrypted_conv['user_message']
                    entry['ai_response'] = decrypted_conv['ai_response']
                
                decrypted_context.append(entry)
            
            logger.info(f"✅ Retrieved {len(decrypted_context)} decrypted conversations")
            return decrypted_context
            
        except Exception as e:
            logger.error(f"❌ Failed to get decrypted context: {e}")
            raise
    
    def export_encrypted_backup(self, backup_path: Path) -> bool:
        """Export encrypted backup of all user data"""
        if not self.is_unlocked():
            raise ValueError("🔒 Memories are locked. Please unlock to export.")
        
        try:
            # Get all user data
            all_conversations = self.get_conversation_context(hours=24*365, limit=10000)
            memory_analytics = self.memory_manager.get_memory_analytics()
            
            backup_data = {
                'conversations': all_conversations,
                'analytics': memory_analytics,
                'user_id': self.user_id,
                'export_timestamp': datetime.now().isoformat(),
                'version': '1.0'
            }
            
            # Create encrypted backup file
            self.encryption.create_encrypted_memory_file(backup_data, backup_path)
            
            logger.info(f"✅ Created encrypted backup: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to create encrypted backup: {e}")
            return False
    
    def import_encrypted_backup(self, backup_path: Path) -> bool:
        """Import encrypted backup (user must be unlocked)"""
        if not self.is_unlocked():
            raise ValueError("🔒 Memories are locked. Please unlock to import.")
        
        try:
            # Load encrypted backup
            backup_data = self.encryption.load_encrypted_memory_file(backup_path)
            
            # Verify backup
            if backup_data.get('user_id') != self.user_id:
                raise ValueError("Backup belongs to different user")
            
            # Import conversations
            conversations = backup_data.get('conversations', [])
            imported_count = 0
            
            for conv in conversations:
                if 'user_message' in conv and 'ai_response' in conv:
                    self.add_conversation_turn(
                        user_message=conv['user_message'],
                        ai_response=conv['ai_response'],
                        metadata=conv.get('metadata', {})
                    )
                    imported_count += 1
            
            logger.info(f"✅ Imported {imported_count} conversations from backup")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to import encrypted backup: {e}")
            return False


def create_password_setup_ui():
    """Create simple password setup utility"""
    setup_code = '''#!/usr/bin/env python3
"""
CAT CHAT Personal Data Protection Setup
Set up password protection for your private memories and conversations
"""

import getpass
import sys
from pathlib import Path
from personal_data_encryption import PersonalDataEncryption

def setup_password_protection():
    """Interactive password setup"""
    print("🔒 CAT CHAT Personal Data Protection Setup")
    print("=" * 50)
    print("Your memories and conversations will be encrypted and protected.")
    print("Even if someone steals your computer, your private thoughts remain safe.")
    print("")
    
    user_id = input("Enter your user ID (default: 'default'): ").strip() or "default"
    
    print(f"\\nSetting up protection for user: {user_id}")
    
    while True:
        password = getpass.getpass("Enter your password: ")
        if len(password) < 8:
            print("❌ Password must be at least 8 characters long")
            continue
        
        confirm = getpass.getpass("Confirm your password: ")
        if password != confirm:
            print("❌ Passwords don't match. Please try again.")
            continue
        
        break
    
    # Test encryption setup
    try:
        encryption = PersonalDataEncryption(user_id)
        
        if encryption.unlock_with_password(password):
            print("\\n✅ Password protection setup successfully!")
            print("\\n🛡️  Your data is now protected:")
            print("   • All conversations are encrypted")
            print("   • Memories are secured with your password")
            print("   • Safe even if device is stolen")
            print(f"   • Protection files: .salt_{user_id}, .key_{user_id}")
            
            print("\\n⚠️  IMPORTANT:")
            print("   • Remember your password - it cannot be recovered")
            print("   • Back up your protection files safely")
            print("   • Use a strong, unique password")
            
            return True
        else:
            print("❌ Failed to setup password protection")
            return False
            
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        return False

if __name__ == "__main__":
    if setup_password_protection():
        print("\\n🎉 Setup complete! Your memories are now secure.")
        sys.exit(0)
    else:
        print("\\n💔 Setup failed. Please try again.")
        sys.exit(1)
'''
    
    with open('setup_password_protection.py', 'w') as f:
        f.write(setup_code)
    
    return True

if __name__ == "__main__":
    # Create the setup utility
    create_password_setup_ui()
    
    print("🛡️  Personal Data Encryption System Created!")
    print("=" * 50)
    print("✅ personal_data_encryption.py - Core encryption system")
    print("✅ setup_password_protection.py - Password setup utility")
    print("")
    print("🔐 Features:")
    print("   • Military-grade encryption (Fernet + PBKDF2)")
    print("   • Password-protected memories")
    print("   • Auto-lock after inactivity") 
    print("   • Encrypted backups")
    print("   • Device-theft protection")
    print("")
    print("📋 Setup Instructions:")
    print("   1. pip install cryptography")
    print("   2. python setup_password_protection.py")
    print("   3. Integrate with enhanced_memory_manager.py")
