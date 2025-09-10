#!/usr/bin/env python3
"""
CAT CHAT Enhanced Vector Memory
Purpose: Vector database with real semantic embeddings for advanced memory retrieval
Version: 2.0 - Integrated for Local CatChat
"""

import sqlite3
import json
import numpy as np
import logging
import pickle
import time
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from collections import defaultdict

# Real embeddings implementation
try:
    from sentence_transformers import SentenceTransformer
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    logging.warning("sentence-transformers not available - falling back to hash vectors")
    EMBEDDINGS_AVAILABLE = False

logger = logging.getLogger(__name__)

class EnhancedVectorMemory:
    """Enhanced vector memory storage with real semantic embeddings"""
    
    def __init__(self, db_path: Path = None, vector_dim: int = 384, 
                 model_name: str = 'all-MiniLM-L6-v2'):
        self.db_path = Path(db_path or 'memory.db')
        self.vector_dim = vector_dim
        self.model_name = model_name
        self.conn = None
        
        # Initialize embedding model
        self.model = None
        self.embeddings_enabled = False
        self._init_embedding_model()
        
        # Simple cache
        self.embedding_cache = {}
        
        # Initialize database
        self._init_database()
        
        logger.info(f"Enhanced Vector Memory initialized - Embeddings: {self.embeddings_enabled}")
    
    def _init_embedding_model(self):
        """Initialize the sentence transformer model"""
        try:
            if EMBEDDINGS_AVAILABLE:
                self.model = SentenceTransformer(self.model_name)
                self.embeddings_enabled = True
                logger.info(f"Loaded embedding model: {self.model_name}")
            else:
                logger.warning("Using hash vectors - install sentence-transformers for real embeddings")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            self.embeddings_enabled = False
    
    def _init_database(self):
        """Initialize SQLite database with enhanced schema"""
        try:
            self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            
            cursor = self.conn.cursor()
            
            # Enhanced vector storage table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS vectors (
                    id TEXT PRIMARY KEY,
                    text TEXT NOT NULL,
                    vector BLOB NOT NULL,
                    metadata TEXT,
                    created_at REAL,
                    updated_at REAL,
                    category TEXT,
                    importance REAL DEFAULT 0.5,
                    embedding_model TEXT,
                    access_count INTEGER DEFAULT 0
                )
            """)
            
            # Create indices
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_category ON vectors(category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_importance ON vectors(importance)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON vectors(created_at)")
            
            self.conn.commit()
            logger.info("Enhanced database schema initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    def _generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text with caching"""
        text_hash = hashlib.sha256(text.encode()).hexdigest()[:16]
        
        # Check cache
        if text_hash in self.embedding_cache:
            return self.embedding_cache[text_hash]
        
        if self.embeddings_enabled and self.model:
            try:
                # Generate real embedding
                embedding = self.model.encode(text, convert_to_numpy=True)
                embedding = embedding.astype(np.float32)
                
                # Normalize
                norm = np.linalg.norm(embedding)
                if norm > 0:
                    embedding = embedding / norm
                
                # Cache
                self.embedding_cache[text_hash] = embedding
                return embedding
                
            except Exception as e:
                logger.error(f"Failed to generate embedding: {e}")
                return self._generate_fallback_vector(text)
        else:
            return self._generate_fallback_vector(text)
    
    def _generate_fallback_vector(self, text: str) -> np.ndarray:
        """Generate fallback hash-based vector"""
        hash_obj = hashlib.sha256(text.encode())
        hash_bytes = hash_obj.digest()
        
        vector = np.frombuffer(hash_bytes, dtype=np.uint8)[:self.vector_dim]
        
        if len(vector) < self.vector_dim:
            vector = np.pad(vector, (0, self.vector_dim - len(vector)))
        
        vector = vector.astype(np.float32) / 255.0
        vector = vector / (np.linalg.norm(vector) + 1e-8)
        
        return vector
    
    def add_vector(self, text: str, vector: np.ndarray = None, 
                  metadata: Dict = None, category: str = None,
                  importance: float = 0.5) -> str:
        """Add a vector to memory"""
        try:
            if vector is None:
                vector = self._generate_embedding(text)
            
            vector_id = self._generate_id(text)
            vector_blob = pickle.dumps(vector)
            metadata_json = json.dumps(metadata or {})
            
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO vectors 
                (id, text, vector, metadata, created_at, updated_at, category, 
                 importance, embedding_model, access_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
            """, (
                vector_id, text, vector_blob, metadata_json,
                time.time(), time.time(), category or 'general',
                importance, self.model_name
            ))
            
            self.conn.commit()
            return vector_id
            
        except Exception as e:
            logger.error(f"Failed to add vector: {e}")
            return None
    
    def search_similar(self, query_vector: np.ndarray = None, query_text: str = None,
                      top_k: int = 10, category: str = None, threshold: float = 0.3) -> List[Dict]:
        """Search for similar vectors"""
        try:
            if query_text and query_vector is None:
                query_vector = self._generate_embedding(query_text)
            
            if query_vector is None:
                return []
            
            # Get vectors from database
            cursor = self.conn.cursor()
            sql = "SELECT * FROM vectors"
            params = []
            
            if category:
                sql += " WHERE category = ?"
                params.append(category)
            
            sql += " ORDER BY importance DESC"
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            
            # Calculate similarities
            results = []
            for row in rows:
                try:
                    stored_vector = pickle.loads(row['vector'])
                    similarity = self._cosine_similarity(query_vector, stored_vector)
                    
                    if similarity >= threshold:
                        result = self._row_to_dict(row)
                        result['similarity'] = float(similarity)
                        results.append(result)
                        
                except Exception as e:
                    logger.error(f"Error processing vector {row['id']}: {e}")
                    continue
            
            # Sort by similarity and return top_k
            results.sort(key=lambda x: x['similarity'], reverse=True)
            return results[:top_k]
            
        except Exception as e:
            logger.error(f"Failed to search vectors: {e}")
            return []
    
    def search_text(self, query: str, top_k: int = 10, category: str = None) -> List[Dict]:
        """Search vectors by text content"""
        try:
            cursor = self.conn.cursor()
            
            sql = "SELECT * FROM vectors WHERE text LIKE ?"
            params = [f"%{query}%"]
            
            if category:
                sql += " AND category = ?"
                params.append(category)
            
            sql += " ORDER BY importance DESC LIMIT ?"
            params.append(top_k)
            
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            
            return [self._row_to_dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to search by text: {e}")
            return []
    
    def search_hybrid(self, query_text: str, top_k: int = 10, category: str = None,
                     semantic_weight: float = 0.7, text_weight: float = 0.3) -> List[Dict]:
        """Hybrid search combining semantic and text-based search"""
        try:
            # Get semantic results
            semantic_results = self.search_similar(
                query_text=query_text, 
                top_k=top_k * 2,
                category=category,
                threshold=0.1
            )
            
            # Get text-based results
            text_results = self.search_text(
                query=query_text,
                top_k=top_k * 2,
                category=category
            )
            
            # Merge results
            combined_results = {}
            
            for result in semantic_results:
                vector_id = result['id']
                combined_results[vector_id] = result
                combined_results[vector_id]['hybrid_score'] = result.get('similarity', 0) * semantic_weight
            
            for result in text_results:
                vector_id = result['id']
                if vector_id in combined_results:
                    combined_results[vector_id]['hybrid_score'] += text_weight * 0.8
                else:
                    combined_results[vector_id] = result
                    combined_results[vector_id]['hybrid_score'] = text_weight * 0.8
                    combined_results[vector_id]['similarity'] = 0.0
            
            # Sort by hybrid score
            final_results = list(combined_results.values())
            final_results.sort(key=lambda x: x.get('hybrid_score', 0), reverse=True)
            
            return final_results[:top_k]
            
        except Exception as e:
            logger.error(f"Hybrid search failed: {e}")
            return []
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between vectors"""
        try:
            dot_product = np.dot(vec1, vec2)
            return float(np.clip(dot_product, -1.0, 1.0))
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return 0.0
    
    def _row_to_dict(self, row: sqlite3.Row) -> Dict:
        """Convert database row to dictionary"""
        result = {
            'id': row['id'],
            'text': row['text'],
            'category': row['category'],
            'importance': row['importance'],
            'created_at': row['created_at'],
            'access_count': row.get('access_count', 0)
        }
        
        if 'metadata' in row:
            try:
                result['metadata'] = json.loads(row['metadata'])
            except:
                result['metadata'] = {}
        
        return result
    
    def _generate_id(self, text: str) -> str:
        """Generate unique ID for text"""
        content = f"{text}_{time.time()}_{id(self)}"
        return hashlib.md5(content.encode()).hexdigest()[:12]
    
    def get_memory_analytics(self) -> Dict:
        """Get comprehensive memory analytics"""
        try:
            cursor = self.conn.cursor()
            
            # Total vectors
            cursor.execute("SELECT COUNT(*) as count FROM vectors")
            total_vectors = cursor.fetchone()['count']
            
            # Categories
            cursor.execute("SELECT category, COUNT(*) as count FROM vectors GROUP BY category")
            categories = {row['category']: row['count'] for row in cursor.fetchall()}
            
            return {
                'total_vectors': total_vectors,
                'categories': categories,
                'embeddings_enabled': self.embeddings_enabled,
                'cache_size': len(self.embedding_cache)
            }
            
        except Exception as e:
            logger.error(f"Failed to get analytics: {e}")
            return {}
    
    def optimize_memory(self, max_vectors: int = 100000, importance_threshold: float = 0.3) -> Dict:
        """Optimize memory by removing low-value vectors"""
        try:
            cursor = self.conn.cursor()
            
            # Remove low-importance vectors
            cursor.execute("""
                DELETE FROM vectors 
                WHERE importance < ? AND access_count = 0
            """, (importance_threshold,))
            removed = cursor.rowcount
            
            # Vacuum database
            cursor.execute("VACUUM")
            self.conn.commit()
            
            return {'removed': removed}
            
        except Exception as e:
            logger.error(f"Memory optimization failed: {e}")
            return {}
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

# Backward compatibility alias
VectorMemory = EnhancedVectorMemory
