#!/usr/bin/env python3
"""
CAT CHAT Database Optimization & Scaling System
Purpose: Multi-database architecture with performance optimization
Priority 2.5: Database Optimization & Scaling Implementation
"""

import sqlite3
import logging
import time
import json
import threading
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from datetime import datetime, timedelta
from contextlib import contextmanager
import hashlib

logger = logging.getLogger(__name__)

@dataclass
class DatabaseConfig:
    """Database configuration settings"""
    type: str  # 'sqlite', 'postgresql', 'redis'
    path: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    database: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    pool_size: int = 5
    max_connections: int = 20
    timeout: int = 30

class DatabasePool:
    """Connection pool for database connections"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connections = []
        self.available_connections = []
        self.in_use_connections = set()
        self.lock = threading.Lock()
        self.max_size = config.pool_size
        
        # Initialize connection pool
        self._initialize_pool()
    
    def _initialize_pool(self):
        """Initialize the connection pool"""
        for _ in range(self.max_size):
            conn = self._create_connection()
            if conn:
                self.connections.append(conn)
                self.available_connections.append(conn)
    
    def _create_connection(self):
        """Create a new database connection"""
        try:
            if self.config.type == 'sqlite':
                conn = sqlite3.connect(
                    self.config.path,
                    timeout=self.config.timeout,
                    check_same_thread=False
                )
                conn.row_factory = sqlite3.Row
                # Enable WAL mode for better concurrency
                conn.execute("PRAGMA journal_mode=WAL")
                conn.execute("PRAGMA synchronous=NORMAL")
                conn.execute("PRAGMA cache_size=10000")
                conn.execute("PRAGMA temp_store=MEMORY")
                return conn
            else:
                # Placeholder for other database types
                logger.warning(f"Database type {self.config.type} not yet implemented")
                return None
        except Exception as e:
            logger.error(f"Failed to create database connection: {e}")
            return None
    
    @contextmanager
    def get_connection(self):
        """Get a connection from the pool"""
        conn = None
        try:
            with self.lock:
                if self.available_connections:
                    conn = self.available_connections.pop()
                    self.in_use_connections.add(conn)
                else:
                    # Create temporary connection if pool is exhausted
                    conn = self._create_connection()
            
            yield conn
            
        finally:
            if conn:
                with self.lock:
                    if conn in self.in_use_connections:
                        self.in_use_connections.remove(conn)
                        self.available_connections.append(conn)
    
    def close_all(self):
        """Close all connections in the pool"""
        with self.lock:
            for conn in self.connections:
                try:
                    conn.close()
                except:
                    pass
            self.connections.clear()
            self.available_connections.clear()
            self.in_use_connections.clear()

class OptimizedSQLiteManager:
    """Optimized SQLite manager with performance enhancements"""
    
    def __init__(self, db_path: str, pool_size: int = 5):
        self.db_path = Path(db_path)
        self.config = DatabaseConfig(
            type='sqlite',
            path=str(self.db_path),
            pool_size=pool_size
        )
        self.pool = DatabasePool(self.config)
        self.cache = {}
        self.cache_lock = threading.Lock()
        self.cache_ttl = 300  # 5 minutes
        
        # Create tables if they don't exist
        self._initialize_tables()
        
        # Background maintenance thread
        self.maintenance_thread = threading.Thread(target=self._maintenance_loop, daemon=True)
        self.maintenance_running = True
        self.maintenance_thread.start()
        
        logger.info(f"✅ OptimizedSQLiteManager initialized: {db_path}")
    
    def _initialize_tables(self):
        """Initialize database tables with optimizations"""
        with self.pool.get_connection() as conn:
            cursor = conn.cursor()
            
            # Enhanced conversations table with indexes
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    persona_id TEXT DEFAULT 'default',
                    user_message TEXT NOT NULL,
                    ai_response TEXT NOT NULL,
                    timestamp REAL NOT NULL,
                    metadata TEXT DEFAULT '{}',
                    hash TEXT UNIQUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_user_id ON conversations(user_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_timestamp ON conversations(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_persona_id ON conversations(persona_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_hash ON conversations(hash)")
            
            # Memory analytics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS memory_analytics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    metric_name TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    timestamp REAL NOT NULL,
                    metadata TEXT DEFAULT '{}'
                )
            """)
            
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_analytics_user_metric ON memory_analytics(user_id, metric_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_analytics_timestamp ON memory_analytics(timestamp)")
            
            # Task queue table for persistence
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS task_queue (
                    id TEXT PRIMARY KEY,
                    task_type TEXT NOT NULL,
                    priority INTEGER NOT NULL,
                    payload TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at REAL NOT NULL,
                    started_at REAL,
                    completed_at REAL,
                    error_message TEXT,
                    retry_count INTEGER DEFAULT 0,
                    user_id TEXT NOT NULL
                )
            """)
            
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON task_queue(status)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_user_id ON task_queue(user_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_priority ON task_queue(priority)")
            
            conn.commit()
    
    def add_conversation(self, user_id: str, user_message: str, ai_response: str,
                        persona_id: str = 'default', metadata: Dict = None) -> Dict:
        """Add conversation with deduplication and optimization"""
        try:
            # Create hash for deduplication
            content_hash = hashlib.md5(
                f"{user_id}:{user_message}:{ai_response}".encode()
            ).hexdigest()
            
            metadata = metadata or {}
            timestamp = time.time()
            
            with self.pool.get_connection() as conn:
                cursor = conn.cursor()
                
                # Check for duplicates
                cursor.execute(
                    "SELECT id FROM conversations WHERE hash = ?",
                    (content_hash,)
                )
                
                if cursor.fetchone():
                    logger.warning(f"Duplicate conversation detected for user {user_id}")
                    return {"status": "duplicate", "hash": content_hash}
                
                # Insert new conversation
                cursor.execute("""
                    INSERT INTO conversations 
                    (user_id, persona_id, user_message, ai_response, timestamp, metadata, hash)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    user_id, persona_id, user_message, ai_response,
                    timestamp, json.dumps(metadata), content_hash
                ))
                
                conversation_id = cursor.lastrowid
                conn.commit()
                
                # Clear relevant cache
                self._invalidate_cache(f"conversations_{user_id}")
                
                # Update analytics
                self._update_analytics(user_id, 'conversations_added', 1)
                
                return {
                    "status": "added",
                    "id": conversation_id,
                    "hash": content_hash,
                    "timestamp": timestamp
                }
                
        except sqlite3.IntegrityError as e:
            logger.warning(f"Conversation integrity error: {e}")
            return {"status": "error", "error": "duplicate_hash"}
        except Exception as e:
            logger.error(f"Failed to add conversation: {e}")
            return {"status": "error", "error": str(e)}
    
    def get_conversations(self, user_id: str, limit: int = 50, offset: int = 0,
                         hours: int = None, persona_id: str = None) -> List[Dict]:
        """Get conversations with caching and optimization"""
        
        # Create cache key
        cache_key = f"conversations_{user_id}_{limit}_{offset}_{hours}_{persona_id}"
        
        # Check cache first
        cached_result = self._get_cached(cache_key)
        if cached_result:
            return cached_result
        
        try:
            with self.pool.get_connection() as conn:
                cursor = conn.cursor()
                
                # Build query with filters
                query = "SELECT * FROM conversations WHERE user_id = ?"
                params = [user_id]
                
                if hours:
                    cutoff_time = time.time() - (hours * 3600)
                    query += " AND timestamp > ?"
                    params.append(cutoff_time)
                
                if persona_id:
                    query += " AND persona_id = ?"
                    params.append(persona_id)
                
                query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
                params.extend([limit, offset])
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                conversations = []
                for row in rows:
                    conversations.append({
                        'id': row['id'],
                        'user_id': row['user_id'],
                        'persona_id': row['persona_id'],
                        'user_message': row['user_message'],
                        'ai_response': row['ai_response'],
                        'timestamp': row['timestamp'],
                        'metadata': json.loads(row['metadata']) if row['metadata'] else {},
                        'hash': row['hash']
                    })
                
                # Cache the result
                self._set_cached(cache_key, conversations)
                
                return conversations
                
        except Exception as e:
            logger.error(f"Failed to get conversations: {e}")
            return []
    
    def search_conversations(self, user_id: str, query: str, limit: int = 20) -> List[Dict]:
        """Search conversations with FTS optimization"""
        try:
            with self.pool.get_connection() as conn:
                cursor = conn.cursor()
                
                # Use LIKE for basic text search (can be upgraded to FTS)
                search_query = f"%{query}%"
                cursor.execute("""
                    SELECT * FROM conversations 
                    WHERE user_id = ? AND (
                        user_message LIKE ? OR ai_response LIKE ?
                    )
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (user_id, search_query, search_query, limit))
                
                rows = cursor.fetchall()
                
                results = []
                for row in rows:
                    results.append({
                        'id': row['id'],
                        'user_id': row['user_id'],
                        'persona_id': row['persona_id'],
                        'user_message': row['user_message'],
                        'ai_response': row['ai_response'],
                        'timestamp': row['timestamp'],
                        'metadata': json.loads(row['metadata']) if row['metadata'] else {},
                        'relevance_score': 1.0  # Basic scoring
                    })
                
                return results
                
        except Exception as e:
            logger.error(f"Failed to search conversations: {e}")
            return []
    
    def cleanup_old_conversations(self, days: int = 30, user_id: str = None) -> int:
        """Clean up old conversations with optional user filter"""
        try:
            cutoff_time = time.time() - (days * 24 * 3600)
            
            with self.pool.get_connection() as conn:
                cursor = conn.cursor()
                
                if user_id:
                    cursor.execute(
                        "DELETE FROM conversations WHERE user_id = ? AND timestamp < ?",
                        (user_id, cutoff_time)
                    )
                else:
                    cursor.execute(
                        "DELETE FROM conversations WHERE timestamp < ?",
                        (cutoff_time,)
                    )
                
                deleted_count = cursor.rowcount
                conn.commit()
                
                # Clear cache
                self._clear_cache()
                
                logger.info(f"Cleaned up {deleted_count} old conversations")
                return deleted_count
                
        except Exception as e:
            logger.error(f"Failed to cleanup conversations: {e}")
            return 0
    
    def get_user_statistics(self, user_id: str) -> Dict:
        """Get comprehensive user statistics"""
        try:
            with self.pool.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get conversation count
                cursor.execute(
                    "SELECT COUNT(*) as total FROM conversations WHERE user_id = ?",
                    (user_id,)
                )
                total_conversations = cursor.fetchone()['total']
                
                # Get persona distribution
                cursor.execute("""
                    SELECT persona_id, COUNT(*) as count 
                    FROM conversations WHERE user_id = ? 
                    GROUP BY persona_id
                """, (user_id,))
                persona_distribution = {row['persona_id']: row['count'] for row in cursor.fetchall()}
                
                # Get recent activity (last 7 days)
                week_ago = time.time() - (7 * 24 * 3600)
                cursor.execute(
                    "SELECT COUNT(*) as recent FROM conversations WHERE user_id = ? AND timestamp > ?",
                    (user_id, week_ago)
                )
                recent_conversations = cursor.fetchone()['recent']
                
                # Get average response length
                cursor.execute("""
                    SELECT AVG(LENGTH(ai_response)) as avg_length 
                    FROM conversations WHERE user_id = ?
                """, (user_id,))
                avg_response_length = cursor.fetchone()['avg_length'] or 0
                
                return {
                    'user_id': user_id,
                    'total_conversations': total_conversations,
                    'recent_conversations': recent_conversations,
                    'persona_distribution': persona_distribution,
                    'average_response_length': round(avg_response_length, 2),
                    'first_conversation': self._get_first_conversation_time(user_id),
                    'last_conversation': self._get_last_conversation_time(user_id)
                }
                
        except Exception as e:
            logger.error(f"Failed to get user statistics: {e}")
            return {}
    
    def _get_first_conversation_time(self, user_id: str) -> Optional[float]:
        """Get timestamp of first conversation"""
        try:
            with self.pool.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT MIN(timestamp) as first_time FROM conversations WHERE user_id = ?",
                    (user_id,)
                )
                result = cursor.fetchone()
                return result['first_time'] if result['first_time'] else None
        except:
            return None
    
    def _get_last_conversation_time(self, user_id: str) -> Optional[float]:
        """Get timestamp of last conversation"""
        try:
            with self.pool.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT MAX(timestamp) as last_time FROM conversations WHERE user_id = ?",
                    (user_id,)
                )
                result = cursor.fetchone()
                return result['last_time'] if result['last_time'] else None
        except:
            return None
    
    def _update_analytics(self, user_id: str, metric_name: str, value: float):
        """Update analytics metrics"""
        try:
            with self.pool.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO memory_analytics (user_id, metric_name, metric_value, timestamp)
                    VALUES (?, ?, ?, ?)
                """, (user_id, metric_name, value, time.time()))
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to update analytics: {e}")
    
    def _get_cached(self, key: str) -> Optional[Any]:
        """Get item from cache"""
        with self.cache_lock:
            if key in self.cache:
                data, timestamp = self.cache[key]
                if time.time() - timestamp < self.cache_ttl:
                    return data
                else:
                    del self.cache[key]
        return None
    
    def _set_cached(self, key: str, data: Any):
        """Set item in cache"""
        with self.cache_lock:
            self.cache[key] = (data, time.time())
            
            # Limit cache size
            if len(self.cache) > 1000:
                # Remove oldest entries
                oldest_keys = sorted(
                    self.cache.keys(),
                    key=lambda k: self.cache[k][1]
                )[:100]
                for old_key in oldest_keys:
                    del self.cache[old_key]
    
    def _invalidate_cache(self, pattern: str):
        """Invalidate cache entries matching pattern"""
        with self.cache_lock:
            keys_to_remove = [k for k in self.cache.keys() if pattern in k]
            for key in keys_to_remove:
                del self.cache[key]
    
    def _clear_cache(self):
        """Clear all cache"""
        with self.cache_lock:
            self.cache.clear()
    
    def _maintenance_loop(self):
        """Background maintenance tasks"""
        while self.maintenance_running:
            try:
                # Clean up old analytics (keep 30 days)
                cutoff_time = time.time() - (30 * 24 * 3600)
                with self.pool.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "DELETE FROM memory_analytics WHERE timestamp < ?",
                        (cutoff_time,)
                    )
                    conn.commit()
                
                # VACUUM database periodically (once per day)
                last_vacuum_file = Path("last_vacuum.txt")
                should_vacuum = True
                
                if last_vacuum_file.exists():
                    last_vacuum = float(last_vacuum_file.read_text())
                    should_vacuum = time.time() - last_vacuum > (24 * 3600)
                
                if should_vacuum:
                    with self.pool.get_connection() as conn:
                        conn.execute("VACUUM")
                        conn.commit()
                    last_vacuum_file.write_text(str(time.time()))
                    logger.info("Database VACUUM completed")
                
                # Clean cache
                with self.cache_lock:
                    current_time = time.time()
                    expired_keys = [
                        k for k, (_, timestamp) in self.cache.items()
                        if current_time - timestamp > self.cache_ttl
                    ]
                    for key in expired_keys:
                        del self.cache[key]
                
                # Sleep for 1 hour
                time.sleep(3600)
                
            except Exception as e:
                logger.error(f"Maintenance loop error: {e}")
                time.sleep(300)  # Sleep 5 minutes on error
    
    def shutdown(self):
        """Shutdown the database manager"""
        self.maintenance_running = False
        if self.maintenance_thread.is_alive():
            self.maintenance_thread.join(timeout=5)
        self.pool.close_all()
        logger.info("Database manager shutdown complete")

# === GLOBAL DATABASE MANAGER ===

_db_manager = None

def get_database_manager(db_path: str = "data/memory_optimized.db") -> OptimizedSQLiteManager:
    """Get or create global database manager instance"""
    global _db_manager
    
    if _db_manager is None:
        _db_manager = OptimizedSQLiteManager(db_path)
        logger.info("✅ Global database manager initialized")
    
    return _db_manager

def shutdown_database_manager():
    """Shutdown global database manager"""
    global _db_manager
    if _db_manager:
        _db_manager.shutdown()
        _db_manager = None
        logger.info("✅ Global database manager shutdown")

if __name__ == "__main__":
    # Test the database manager
    import tempfile
    
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        db_path = tmp.name
    
    # Create manager
    manager = OptimizedSQLiteManager(db_path)
    
    # Test adding conversations
    result1 = manager.add_conversation(
        user_id="test_user",
        user_message="Hello, how are you?",
        ai_response="I'm doing well, thank you for asking!",
        persona_id="friendly"
    )
    print(f"Added conversation: {result1}")
    
    # Test retrieving conversations
    conversations = manager.get_conversations("test_user", limit=10)
    print(f"Retrieved {len(conversations)} conversations")
    
    # Test statistics
    stats = manager.get_user_statistics("test_user")
    print(f"User statistics: {stats}")
    
    # Test search
    search_results = manager.search_conversations("test_user", "hello")
    print(f"Search results: {len(search_results)}")
    
    # Cleanup
    manager.shutdown()
    Path(db_path).unlink()
    print("Test completed successfully")
