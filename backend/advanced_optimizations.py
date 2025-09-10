#!/usr/bin/env python3
"""
CAT CHAT Advanced Performance & Optional Enhancements
Purpose: Speed optimizations, ChromaDB integration, spaCy NLP, and async processing
"""

import asyncio
import logging
import time
import json
from typing import Dict, List, Optional, Any
from pathlib import Path
import threading
from concurrent.futures import ThreadPoolExecutor
import queue

# Optional imports for enhanced features
try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    logging.warning("spaCy not available - install for advanced NLP features")

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    logging.warning("ChromaDB not available - using SQLite vector storage")

try:
    from transformers import AutoTokenizer, AutoModel
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("Transformers not available - using sentence-transformers")

logger = logging.getLogger(__name__)

class SpeedOptimizer:
    """Comprehensive speed optimizations for CAT CHAT"""
    
    def __init__(self):
        self.response_cache = {}
        self.embedding_cache = {}
        self.nlp_cache = {}
        self.cache_max_size = 10000
        
        # Thread pool for CPU-intensive tasks
        self.thread_pool = ThreadPoolExecutor(max_workers=4)
        
        # Async event loop for I/O operations
        self.loop = None
        self._start_async_loop()
    
    def _start_async_loop(self):
        """Start async event loop in background thread"""
        def run_loop():
            try:
                # Use uvloop if available (Unix only)
                try:
                    import uvloop
                    asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())
                except ImportError:
                    pass
                
                self.loop = asyncio.new_event_loop()
                asyncio.set_event_loop(self.loop)
                self.loop.run_forever()
            except Exception as e:
                logger.error(f"Async loop error: {e}")
        
        loop_thread = threading.Thread(target=run_loop, daemon=True)
        loop_thread.start()
        
        # Wait for loop to initialize
        while self.loop is None:
            time.sleep(0.01)
    
    def cache_response(self, key: str, response: Any, ttl: int = 3600):
        """Cache response with TTL"""
        if len(self.response_cache) >= self.cache_max_size:
            # Remove oldest entries
            oldest_keys = list(self.response_cache.keys())[:100]
            for old_key in oldest_keys:
                del self.response_cache[old_key]
        
        self.response_cache[key] = {
            'data': response,
            'timestamp': time.time(),
            'ttl': ttl
        }
    
    def get_cached_response(self, key: str) -> Optional[Any]:
        """Get cached response if still valid"""
        if key in self.response_cache:
            cached = self.response_cache[key]
            if time.time() - cached['timestamp'] < cached['ttl']:
                return cached['data']
            else:
                del self.response_cache[key]
        return None
    
    async def async_file_operation(self, operation: str, file_path: str, data: Any = None):
        """Async file operations for better performance"""
        try:
            import aiofiles
            
            if operation == 'read':
                async with aiofiles.open(file_path, 'r') as f:
                    return await f.read()
            elif operation == 'write' and data is not None:
                async with aiofiles.open(file_path, 'w') as f:
                    if isinstance(data, dict):
                        await f.write(json.dumps(data, indent=2))
                    else:
                        await f.write(str(data))
                    return True
        except ImportError:
            # Fallback to sync operations
            if operation == 'read':
                with open(file_path, 'r') as f:
                    return f.read()
            elif operation == 'write' and data is not None:
                with open(file_path, 'w') as f:
                    if isinstance(data, dict):
                        json.dump(data, f, indent=2)
                    else:
                        f.write(str(data))
                return True
        except Exception as e:
            logger.error(f"Async file operation error: {e}")
            return None
    
    def schedule_async_task(self, coro):
        """Schedule async task in background loop"""
        if self.loop and not self.loop.is_closed():
            future = asyncio.run_coroutine_threadsafe(coro, self.loop)
            return future
        return None
    
    def optimize_memory_operations(self, memory_manager):
        """Apply speed optimizations to memory operations"""
        # Batch memory operations
        original_add = memory_manager.add_memory_entry_enhanced
        memory_batch = []
        batch_size = 50
        
        def batched_add(entry):
            memory_batch.append(entry)
            if len(memory_batch) >= batch_size:
                # Process batch
                for batch_entry in memory_batch:
                    original_add(batch_entry)
                memory_batch.clear()
            return True
        
        memory_manager.add_memory_entry_enhanced = batched_add
        
        # Cache frequent queries
        original_context = memory_manager.get_feedback_context
        
        def cached_context(query, topic=None):
            cache_key = f"{query}_{topic}"
            cached = self.get_cached_response(cache_key)
            if cached is not None:
                return cached
            
            result = original_context(query, topic)
            self.cache_response(cache_key, result, ttl=1800)  # 30min cache
            return result
        
        memory_manager.get_feedback_context = cached_context
        
        logger.info("Memory operations optimized for speed")

class AdvancedNLPProcessor:
    """Advanced NLP processing with spaCy and transformers"""
    
    def __init__(self):
        self.nlp = None
        self.transformer_model = None
        self.transformer_tokenizer = None
        
        if SPACY_AVAILABLE:
            self._load_spacy_model()
        
        if TRANSFORMERS_AVAILABLE:
            self._load_transformer_model()
    
    def _load_spacy_model(self):
        """Load spaCy model for NLP processing"""
        try:
            # Try to load English model
            models = ['en_core_web_sm', 'en_core_web_md', 'en_core_web_lg']
            for model_name in models:
                try:
                    self.nlp = spacy.load(model_name)
                    logger.info(f"Loaded spaCy model: {model_name}")
                    break
                except OSError:
                    continue
            
            if self.nlp is None:
                logger.warning("No spaCy model found. Install with: python -m spacy download en_core_web_sm")
        except Exception as e:
            logger.error(f"spaCy model loading error: {e}")
    
    def _load_transformer_model(self):
        """Load transformer model for advanced embeddings"""
        try:
            model_name = "microsoft/DialoGPT-medium"  # Good for conversational AI
            self.transformer_tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.transformer_model = AutoModel.from_pretrained(model_name)
            logger.info(f"Loaded transformer model: {model_name}")
        except Exception as e:
            logger.error(f"Transformer model loading error: {e}")
    
    def extract_entities(self, text: str) -> List[Dict]:
        """Extract named entities from text"""
        if not self.nlp:
            return []
        
        try:
            doc = self.nlp(text)
            entities = []
            for ent in doc.ents:
                entities.append({
                    'text': ent.text,
                    'label': ent.label_,
                    'description': spacy.explain(ent.label_),
                    'start': ent.start_char,
                    'end': ent.end_char
                })
            return entities
        except Exception as e:
            logger.error(f"Entity extraction error: {e}")
            return []
    
    def analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment and emotional tone"""
        if not self.nlp:
            return {'sentiment': 'neutral', 'confidence': 0.0}
        
        try:
            doc = self.nlp(text)
            
            # Simple sentiment analysis based on token sentiment
            positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'perfect']
            negative_words = ['bad', 'terrible', 'awful', 'horrible', 'worst', 'hate']
            
            positive_count = sum(1 for token in doc if token.lemma_.lower() in positive_words)
            negative_count = sum(1 for token in doc if token.lemma_.lower() in negative_words)
            
            if positive_count > negative_count:
                return {'sentiment': 'positive', 'confidence': min(positive_count / len(doc), 1.0)}
            elif negative_count > positive_count:\n                return {'sentiment': 'negative', 'confidence': min(negative_count / len(doc), 1.0)}
            else:
                return {'sentiment': 'neutral', 'confidence': 0.5}
        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return {'sentiment': 'neutral', 'confidence': 0.0}
    
    def extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """Extract important keywords from text"""
        if not self.nlp:
            return []
        
        try:
            doc = self.nlp(text)
            
            # Filter for important POS tags
            keywords = []
            for token in doc:
                if (token.pos_ in ['NOUN', 'PROPN', 'ADJ'] and 
                    not token.is_stop and 
                    not token.is_punct and 
                    len(token.text) > 2):
                    keywords.append(token.lemma_.lower())
            
            # Count frequency and return top keywords
            from collections import Counter
            keyword_counts = Counter(keywords)
            return [kw for kw, count in keyword_counts.most_common(max_keywords)]
        except Exception as e:
            logger.error(f"Keyword extraction error: {e}")
            return []

class ChromaDBIntegration:
    """ChromaDB integration for production vector storage"""
    
    def __init__(self, persist_directory: str = "chroma_db"):
        self.client = None
        self.collection = None
        self.persist_directory = persist_directory
        
        if CHROMADB_AVAILABLE:
            self._initialize_chromadb()
    
    def _initialize_chromadb(self):
        """Initialize ChromaDB client and collection"""
        try:
            # Create persistent client
            self.client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="cat_chat_memory",
                metadata={"description": "CAT CHAT enhanced memory vectors"}
            )
            
            logger.info(f"ChromaDB initialized with {self.collection.count()} vectors")
        except Exception as e:
            logger.error(f"ChromaDB initialization error: {e}")
            self.client = None
            self.collection = None
    
    def add_vectors(self, texts: List[str], metadatas: List[Dict], ids: List[str]):
        """Add vectors to ChromaDB"""
        if not self.collection:
            return False
        
        try:
            self.collection.add(
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            return True
        except Exception as e:
            logger.error(f"ChromaDB add error: {e}")
            return False
    
    def search_vectors(self, query_text: str, n_results: int = 10) -> List[Dict]:
        """Search vectors in ChromaDB"""
        if not self.collection:
            return []
        
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    formatted_results.append({
                        'text': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'similarity': 1.0 - results['distances'][0][i] if results['distances'] else 0.0
                    })
            
            return formatted_results
        except Exception as e:
            logger.error(f"ChromaDB search error: {e}")
            return []
    
    def get_collection_stats(self) -> Dict:
        """Get ChromaDB collection statistics"""
        if not self.collection:
            return {'status': 'unavailable'}
        
        try:
            return {
                'status': 'active',
                'total_vectors': self.collection.count(),
                'collection_name': self.collection.name
            }
        except Exception as e:
            logger.error(f"ChromaDB stats error: {e}")
            return {'status': 'error', 'error': str(e)}

class AdvancedMemorySharding:
    """Memory sharding for large datasets"""
    
    def __init__(self, shard_size: int = 50000):
        self.shard_size = shard_size
        self.shards = {}
        self.shard_index = {}
    
    def determine_shard(self, content: str) -> str:
        """Determine which shard content belongs to"""
        # Simple hash-based sharding
        import hashlib
        hash_value = int(hashlib.md5(content.encode()).hexdigest(), 16)
        shard_id = f"shard_{hash_value % 10}"  # 10 shards max
        return shard_id
    
    def add_to_shard(self, content: str, metadata: Dict) -> str:
        """Add content to appropriate shard"""
        shard_id = self.determine_shard(content)
        
        if shard_id not in self.shards:
            self.shards[shard_id] = []
        
        if len(self.shards[shard_id]) >= self.shard_size:
            # Create new shard
            new_shard_id = f"{shard_id}_{len([s for s in self.shards.keys() if s.startswith(shard_id)])}"
            self.shards[new_shard_id] = []
            shard_id = new_shard_id
        
        self.shards[shard_id].append({'content': content, 'metadata': metadata})
        return shard_id
    
    def search_shards(self, query: str, max_results: int = 50) -> List[Dict]:
        """Search across all shards"""
        results = []
        
        for shard_id, shard_data in self.shards.items():
            for item in shard_data:
                if query.lower() in item['content'].lower():
                    results.append({
                        'content': item['content'],
                        'metadata': item['metadata'],
                        'shard_id': shard_id
                    })
                    
                    if len(results) >= max_results:
                        return results
        
        return results

# Integration function for CAT CHAT
def apply_advanced_optimizations(memory_manager, vector_memory):
    """Apply all advanced optimizations to CAT CHAT"""
    
    optimizations_applied = []
    
    # 1. Speed Optimizations
    try:
        speed_optimizer = SpeedOptimizer()
        speed_optimizer.optimize_memory_operations(memory_manager)
        optimizations_applied.append("Speed optimization")
    except Exception as e:
        logger.error(f"Speed optimization failed: {e}")
    
    # 2. Advanced NLP
    if SPACY_AVAILABLE:
        try:
            nlp_processor = AdvancedNLPProcessor()
            # Enhance memory manager with NLP capabilities
            memory_manager.nlp_processor = nlp_processor
            optimizations_applied.append("Advanced NLP processing")
        except Exception as e:
            logger.error(f"NLP integration failed: {e}")
    
    # 3. ChromaDB Integration
    if CHROMADB_AVAILABLE:
        try:
            chromadb_integration = ChromaDBIntegration()
            vector_memory.chromadb = chromadb_integration
            optimizations_applied.append("ChromaDB vector storage")
        except Exception as e:
            logger.error(f"ChromaDB integration failed: {e}")
    
    # 4. Memory Sharding
    try:
        memory_sharding = AdvancedMemorySharding()
        memory_manager.sharding = memory_sharding
        optimizations_applied.append("Memory sharding")
    except Exception as e:
        logger.error(f"Memory sharding failed: {e}")
    
    logger.info(f"Applied optimizations: {', '.join(optimizations_applied)}")
    return optimizations_applied

# Daemon Whisperer specialized enhancements
class DaemonWhispererEnhancer:
    """Specialized enhancements for Daemon Whisperer persona"""
    
    def __init__(self, memory_manager):
        self.memory_manager = memory_manager
        self.strategic_patterns = {}
        self.business_insights = {}
        self.prediction_accuracy = 0.0
    
    def enhance_proactive_intelligence(self):
        """Enhance proactive intelligence specifically for business contexts"""
        
        # Business pattern recognition
        business_triggers = {
            'strategic_planning': ['strategy', 'plan', 'roadmap', 'vision', 'goals'],
            'competitive_analysis': ['competitor', 'market', 'advantage', 'positioning'],
            'workflow_optimization': ['process', 'efficiency', 'workflow', 'automation'],
            'decision_support': ['decide', 'choice', 'option', 'evaluate', 'recommend']
        }
        
        # Enhanced context prediction for business scenarios
        def predict_business_context(query: str) -> List[str]:
            predictions = []
            query_lower = query.lower()
            
            for pattern, triggers in business_triggers.items():
                if any(trigger in query_lower for trigger in triggers):
                    if pattern == 'strategic_planning':\n                        predictions.extend([\n                            \"Market analysis framework\",\n                            \"Competitive positioning strategy\",\n                            \"Resource allocation priorities\"\n                        ])\n                    elif pattern == 'competitive_analysis':\n                        predictions.extend([\n                            \"Competitor intelligence gathering\",\n                            \"Market differentiation opportunities\",\n                            \"Competitive advantage assessment\"\n                        ])\n                    elif pattern == 'workflow_optimization':\n                        predictions.extend([\n                            \"Process efficiency analysis\",\n                            \"Automation opportunities\",\n                            \"Performance metrics framework\"\n                        ])\n                    elif pattern == 'decision_support':\n                        predictions.extend([\n                            \"Decision matrix framework\",\n                            \"Risk assessment analysis\",\n                            \"ROI impact evaluation\"\n                        ])\n            \n            return predictions[:5]  # Top 5 predictions\n        \n        # Integrate with memory manager\n        if hasattr(self.memory_manager, 'context_predictor'):\n            original_predict = self.memory_manager.context_predictor.predict_context_needs\n            \n            def enhanced_predict(query: str, task_type: str = \"chat\") -> List[str]:\n                base_predictions = original_predict(query, task_type)\n                business_predictions = predict_business_context(query)\n                \n                # Combine and deduplicate\n                all_predictions = base_predictions + business_predictions\n                return list(dict.fromkeys(all_predictions))  # Remove duplicates\n            \n            self.memory_manager.context_predictor.predict_context_needs = enhanced_predict
    \n    def add_strategic_insights(self, query: str, response: str, feedback: str = None):\n        \"\"\"Learn strategic patterns from interactions\"\"\"\n        try:\n            # Extract strategic elements\n            strategic_keywords = ['strategy', 'market', 'competitive', 'growth', 'revenue', \n                                'efficiency', 'optimization', 'decision', 'risk', 'opportunity']\n            \n            query_lower = query.lower()\n            if any(keyword in query_lower for keyword in strategic_keywords):\n                # Store strategic interaction\n                insight_key = self._extract_strategic_theme(query)\n                if insight_key not in self.strategic_patterns:\n                    self.strategic_patterns[insight_key] = []\n                \n                self.strategic_patterns[insight_key].append({\n                    'query': query,\n                    'response': response,\n                    'feedback': feedback,\n                    'timestamp': time.time()\n                })\n                \n                # Limit pattern storage\n                if len(self.strategic_patterns[insight_key]) > 50:\n                    self.strategic_patterns[insight_key] = self.strategic_patterns[insight_key][-50:]\n        \n        except Exception as e:\n            logger.error(f\"Strategic insights error: {e}\")\n    \n    def _extract_strategic_theme(self, query: str) -> str:\n        \"\"\"Extract strategic theme from query\"\"\"\n        themes = {\n            'market_analysis': ['market', 'competition', 'industry', 'segment'],\n            'strategic_planning': ['strategy', 'plan', 'roadmap', 'vision'],\n            'operational_efficiency': ['process', 'efficiency', 'workflow', 'operations'],\n            'financial_strategy': ['revenue', 'profit', 'cost', 'investment', 'ROI'],\n            'risk_management': ['risk', 'threat', 'mitigation', 'contingency']\n        }\n        \n        query_lower = query.lower()\n        for theme, keywords in themes.items():\n            if any(keyword in query_lower for keyword in keywords):\n                return theme\n        \n        return 'general_business'\n    \n    def get_strategic_intelligence(self, query: str) -> Dict:\n        \"\"\"Provide strategic intelligence based on learned patterns\"\"\"\n        theme = self._extract_strategic_theme(query)\n        \n        if theme in self.strategic_patterns:\n            patterns = self.strategic_patterns[theme]\n            return {\n                'theme': theme,\n                'pattern_count': len(patterns),\n                'recent_insights': patterns[-3:],  # Last 3 interactions\n                'success_rate': self._calculate_theme_success_rate(patterns)\n            }\n        \n        return {'theme': theme, 'pattern_count': 0}
    \n    def _calculate_theme_success_rate(self, patterns: List[Dict]) -> float:\n        \"\"\"Calculate success rate for strategic theme\"\"\"\n        if not patterns:\n            return 0.0\n        \n        positive_feedback = sum(1 for p in patterns if p.get('feedback') == 'yes')\n        total_with_feedback = sum(1 for p in patterns if p.get('feedback') is not None)\n        \n        if total_with_feedback == 0:\n            return 0.5  # Neutral when no feedback\n        \n        return positive_feedback / total_with_feedback
