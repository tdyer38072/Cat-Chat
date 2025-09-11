#!/usr/bin/env python3
"""
CAT CHAT v3.0 - Memory Service (Production Safe)
Purpose: Memory management service with graceful fallbacks
"""

import os
import json
import logging
import sqlite3
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import threading

logger = logging.getLogger(__name__)

class MemoryService:
    """
    Production-safe memory service with fallback capabilities
    """
    
    def __init__(self):
        self.available = False
        self.enhanced_available = False
        self.basic_storage = {}
        self.db_path = None
        self.lock = threading.Lock()
        
        self._initialize_memory()
    
    def _initialize_memory(self):
        """Initialize memory service with graceful fallbacks"""
        try:
            # Try to initialize enhanced memory manager
            try:
                from enhanced_memory_manager import EnhancedMemoryManager
                self.enhanced_memory = EnhancedMemoryManager()
                self.enhanced_available = True
                logger.info("✅ Enhanced memory manager loaded")
            except ImportError:
                logger.info("⚠️ Enhanced memory manager not found, using basic memory")
                self.enhanced_memory = None
            except Exception as e:
                logger.warning(f"⚠️ Enhanced memory initialization failed: {e}")
                self.enhanced_memory = None
            
            # Initialize basic SQLite database
            try:
                self.db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'memory.db')
                os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
                
                self._create_basic_tables()
                self.available = True
                logger.info("✅ Basic memory database initialized")
                
            except Exception as e:
                logger.warning(f"⚠️ Database initialization failed: {e}")
                # Fall back to in-memory storage
                self.available = True
                logger.info("✅ In-memory storage available")
                
        except Exception as e:
            logger.error(f"❌ Memory service initialization failed: {e}")
            self.available = False
    
    def _create_basic_tables(self):
        """Create basic memory tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS conversations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id TEXT,
                        message TEXT,
                        response TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        metadata TEXT
                    )
                ''')
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS settings (
                        user_id TEXT PRIMARY KEY,
                        settings TEXT,
                        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.commit()
        except Exception as e:
            logger.warning(f"⚠️ Table creation failed: {e}")
    
    def add_conversation_turn(self, user_message: str, ai_response: str, 
                            user_id: str = "default", metadata: Dict = None, persona_id: str = "default") -> Dict:
        """Add conversation turn to memory with ethical AI protection"""
        try:
            with self.lock:
                # Try enhanced memory first (now with ethical protection)
                if self.enhanced_available and self.enhanced_memory:
                    try:
                        # Use the new process_response method with ethical protection
                        enhanced_response, catification_trigger = self.enhanced_memory.process_response(
                            response=ai_response,
                            persona_id=persona_id,
                            user_prompt=user_message,
                            user_id=user_id
                        )
                        
                        return {
                            'success': True,
                            'catification_trigger': catification_trigger,
                            'ethical_protection_active': True,
                            'response': enhanced_response
                        }
                    except Exception as e:
                        logger.warning(f"⚠️ Enhanced memory failed: {e}")
                
                # Fall back to basic storage (without ethical protection)
                if self.db_path:
                    try:
                        with sqlite3.connect(self.db_path) as conn:
                            conn.execute(
                                "INSERT INTO conversations (user_id, message, response, metadata) VALUES (?, ?, ?, ?)",
                                (user_id, user_message, ai_response, json.dumps(metadata or {}))
                            )
                            conn.commit()
                            return {
                                'success': True,
                                'catification_trigger': None,
                                'ethical_protection_active': False,
                                'response': ai_response,
                                'warning': 'No ethical protection - enhanced memory unavailable'
                            }
                    except Exception as e:
                        logger.warning(f"⚠️ Database storage failed: {e}")
                
                # Final fallback to in-memory storage
                if user_id not in self.basic_storage:
                    self.basic_storage[user_id] = []
                
                self.basic_storage[user_id].append({
                    'user_message': user_message,
                    'ai_response': ai_response,
                    'timestamp': datetime.now().isoformat(),
                    'metadata': metadata or {}
                })
                
                # Keep only last 100 messages per user
                if len(self.basic_storage[user_id]) > 100:
                    self.basic_storage[user_id] = self.basic_storage[user_id][-100:]
                
                return {
                    'success': True,
                    'catification_trigger': None,
                    'ethical_protection_active': False,
                    'response': ai_response,
                    'warning': 'No ethical protection - using basic storage'
                }
                
        except Exception as e:
            logger.error(f"❌ Failed to store conversation: {e}")
            return {
                'success': False,
                'catification_trigger': None,
                'ethical_protection_active': False,
                'error': str(e)
            }
    
    def search_memories(self, query: str, limit: int = 10, user_id: str = "default") -> List[Dict]:
        """Search memories"""
        try:
            # Try enhanced memory search first
            if self.enhanced_available and self.enhanced_memory:
                try:
                    results = self.enhanced_memory.search_memories(query, limit)
                    if results:
                        return results
                except Exception as e:
                    logger.warning(f"⚠️ Enhanced search failed: {e}")
            
            # Fall back to basic search
            memories = []
            
            if self.db_path:
                try:
                    with sqlite3.connect(self.db_path) as conn:
                        cursor = conn.execute('''
                            SELECT message, response, timestamp, metadata 
                            FROM conversations 
                            WHERE user_id = ? AND (message LIKE ? OR response LIKE ?)
                            ORDER BY timestamp DESC LIMIT ?
                        ''', (user_id, f'%{query}%', f'%{query}%', limit))
                        
                        for row in cursor:
                            memories.append({
                                'user_message': row[0],
                                'ai_response': row[1],
                                'timestamp': row[2],
                                'metadata': json.loads(row[3] or '{}'),
                                'relevance_score': 0.8  # Basic relevance
                            })
                except Exception as e:
                    logger.warning(f"⚠️ Database search failed: {e}")
            
            # Search in-memory storage if database failed
            if not memories and user_id in self.basic_storage:
                query_lower = query.lower()
                for item in reversed(self.basic_storage[user_id]):
                    if (query_lower in item['user_message'].lower() or 
                        query_lower in item['ai_response'].lower()):
                        memories.append({
                            'user_message': item['user_message'],
                            'ai_response': item['ai_response'],
                            'timestamp': item['timestamp'],
                            'metadata': item['metadata'],
                            'relevance_score': 0.7
                        })
                        if len(memories) >= limit:
                            break
            
            return memories
            
        except Exception as e:
            logger.error(f"❌ Memory search failed: {e}")
            return []
    
    def get_enhanced_context(self, prompt: str, persona_id: str = None, 
                           task_type: str = "chat") -> str:
        """Get enhanced context for AI prompts"""
        try:
            # Try enhanced memory manager first
            if self.enhanced_available and self.enhanced_memory:
                try:
                    return self.enhanced_memory.get_enhanced_context(prompt, persona_id, task_type)
                except Exception as e:
                    logger.warning(f"⚠️ Enhanced context failed: {e}")
            
            # Basic context from recent memories
            recent_memories = self.search_memories(prompt, limit=3)
            if recent_memories:
                context = "Recent relevant conversation:\n"
                for memory in recent_memories[:2]:  # Use top 2 results
                    context += f"Previous: {memory['user_message'][:100]}...\n"
                    context += f"Response: {memory['ai_response'][:100]}...\n\n"
                return context
            
            return ""
            
        except Exception as e:
            logger.error(f"❌ Context generation failed: {e}")
            return ""
    
    def get_conversation_history(self, user_id: str = "default", limit: int = 20) -> List[Dict]:
        """Get conversation history"""
        try:
            if self.db_path:
                try:
                    with sqlite3.connect(self.db_path) as conn:
                        cursor = conn.execute('''
                            SELECT message, response, timestamp, metadata 
                            FROM conversations 
                            WHERE user_id = ?
                            ORDER BY timestamp DESC LIMIT ?
                        ''', (user_id, limit))
                        
                        history = []
                        for row in cursor:
                            history.append({
                                'user_message': row[0],
                                'ai_response': row[1],
                                'timestamp': row[2],
                                'metadata': json.loads(row[3] or '{}')
                            })
                        return list(reversed(history))  # Return in chronological order
                except Exception as e:
                    logger.warning(f"⚠️ Database history failed: {e}")
            
            # Fall back to in-memory storage
            if user_id in self.basic_storage:
                return self.basic_storage[user_id][-limit:]
            
            return []
            
        except Exception as e:
            logger.error(f"❌ History retrieval failed: {e}")
            return []
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory system statistics including ethical AI metrics"""
        try:
            stats = {
                'available': self.available,
                'enhanced_available': self.enhanced_available,
                'storage_type': 'in_memory',
                'ethical_protection': {
                    'active': self.enhanced_available and self.enhanced_memory and hasattr(self.enhanced_memory, 'sentiment_controller'),
                    'sentiment_controller_available': False
                }
            }
            
            if self.enhanced_available and self.enhanced_memory:
                try:
                    # Get enhanced stats including ethical AI metrics
                    enhanced_stats = self.enhanced_memory.get_memory_analytics()
                    stats.update(enhanced_stats)
                    
                    # Check for sentiment controller
                    if hasattr(self.enhanced_memory, 'sentiment_controller') and self.enhanced_memory.sentiment_controller:
                        stats['ethical_protection']['sentiment_controller_available'] = True
                        stats['ethical_protection']['catification_stats'] = self.enhanced_memory.get_catification_stats()
                    
                    return stats
                except Exception as e:
                    logger.warning(f"⚠️ Enhanced stats failed: {e}")
            
            # Basic stats
            if self.db_path:
                try:
                    with sqlite3.connect(self.db_path) as conn:
                        cursor = conn.execute("SELECT COUNT(*) FROM conversations")
                        total_conversations = cursor.fetchone()[0]
                        stats['total_conversations'] = total_conversations
                        stats['storage_type'] = 'database'
                except Exception as e:
                    logger.warning(f"⚠️ Database stats failed: {e}")
            else:
                stats['total_conversations'] = sum(len(convs) for convs in self.basic_storage.values())
                stats['users'] = len(self.basic_storage)
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ Stats generation failed: {e}")
            return {'available': False, 'error': str(e)}
    
    def get_catification_history(self, user_id: str = "default", limit: int = 10) -> List[Dict]:
        """Get catification trigger history for user"""
        try:
            if self.enhanced_available and self.enhanced_memory:
                catifications = self.enhanced_memory.memory.get('catification_history', [])
                # Filter by user_id and return recent
                user_cats = [c for c in catifications if c.get('user_id') == user_id]
                return user_cats[-limit:]
            return []
        except Exception as e:
            logger.error(f"❌ Failed to get catification history: {e}")
            return []
    
    def get_ethical_protection_status(self) -> Dict[str, Any]:
        """Get ethical AI protection status"""
        try:
            if not self.enhanced_available or not self.enhanced_memory:
                return {
                    'active': False,
                    'reason': 'Enhanced memory manager not available',
                    'protection_level': 'none'
                }
            
            if not hasattr(self.enhanced_memory, 'sentiment_controller') or not self.enhanced_memory.sentiment_controller:
                return {
                    'active': False,
                    'reason': 'Sentiment controller not initialized',
                    'protection_level': 'basic'
                }
            
            # Get full protection status
            controller_stats = self.enhanced_memory.sentiment_controller.get_stats()
            impact_report = self.enhanced_memory.sentiment_controller.get_ethical_impact_report()
            
            return {
                'active': True,
                'protection_level': 'full',
                'controller_stats': controller_stats,
                'impact_report': impact_report,
                'catification_stats': self.enhanced_memory.get_catification_stats()
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to get protection status: {e}")
            return {
                'active': False,
                'reason': f'Error: {str(e)}',
                'protection_level': 'error'
            }
    
    def get_status(self) -> Dict[str, Any]:
        """Get memory service status including ethical protection"""
        status = {
            'available': self.available,
            'enhanced_available': self.enhanced_available,
            'storage_type': 'database' if self.db_path else 'memory',
            'total_users': len(self.basic_storage) if hasattr(self, 'basic_storage') else 0,
            'ethical_protection': self.get_ethical_protection_status()
        }
        
        return status

# Global service instance
_memory_service = None

def get_memory_service() -> MemoryService:
    """Get the global memory service instance"""
    global _memory_service
    if _memory_service is None:
        _memory_service = MemoryService()
    return _memory_service

# For backward compatibility
def create_memory_service():
    """Create memory service (legacy function)"""
    return get_memory_service()

if __name__ == "__main__":
    # Test the service
    service = get_memory_service()
    print(f"Memory Service Status: {service.get_status()}")
