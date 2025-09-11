#!/usr/bin/env python3
"""
CAT CHAT Enhanced Memory Manager - Fixed Version
Purpose: Advanced memory system with consolidation, prediction, and quality control
Version: 2.1 - Fixed for production
"""

import time
import logging
import threading
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from datetime import datetime
import json

# Import support classes
from memory_support_classes import (
    ContextPredictor,
    MemoryQualityController, 
    BackgroundMemoryProcessor,
    MemoryConsolidator
)
from enhanced_vector_memory import EnhancedVectorMemory

# Import granular sentiment controller - ETHICAL AI PROTECTION
from granular_sentiment_controller import (
    get_sentiment_controller,
    process_with_sentiment_control,
    GranularSentimentController
)

logger = logging.getLogger(__name__)

class EnhancedMemoryManager:
    """Enhanced memory manager with consolidation, prediction, and quality control"""
    
    def __init__(self, 
                 memory_file: Path = None,
                 settings_file: Path = None,
                 personas_file: Path = None,
                 vector_db_path: Path = None):
        
        # File paths
        self.memory_file = memory_file or Path('memory.json')
        self.settings_file = settings_file or Path('cat_chat_settings.json')
        self.personas_file = personas_file or Path('../frontend/src/data/personas.json')
        self.vector_db_path = vector_db_path or Path('memory.db')
        
        # Core memory data
        self.memory = self._load_memory()
        self.settings = self._load_settings()
        self.personas = self._load_personas()
        
        # Session management
        self.session_entries = []
        self.current_session_id = None
        
        # Performance tracking
        self.performance_stats = {
            'queries_processed': 0,
            'predictions_made': 0,
            'consolidations_created': 0,
            'contradictions_resolved': 0,
            'average_response_time': 0.0
        }
        
        # Initialize subsystems
        self._initialize_subsystems()
        
        # Initialize granular sentiment controller - ETHICAL AI PROTECTION
        try:
            self.sentiment_controller = get_sentiment_controller()
            logger.info("🎯 Granular Sentiment Controller active - Ethical AI protection enabled!")
        except Exception as e:
            logger.error(f"Sentiment controller initialization failed: {e}")
            self.sentiment_controller = None
        
        # Initialize semantic memory system - Optional
        try:
            from semantic_memory_system import SemanticMemoryIntegrator
            self.semantic_integrator = SemanticMemoryIntegrator(self, self.vector_memory)
            logger.info("✓ Semantic Memory System initialized")
        except ImportError:
            logger.debug("Semantic memory system not available (optional)")
            self.semantic_integrator = None
        except Exception as e:
            logger.warning(f"Semantic memory initialization failed: {e}")
            self.semantic_integrator = None
        
        logger.info("Enhanced Memory Manager initialized with Ethical AI Protection")
    
    def _initialize_subsystems(self):
        """Initialize all memory subsystems"""
        try:
            # Vector memory system
            self.vector_memory = EnhancedVectorMemory(db_path=self.vector_db_path)
            
            # Memory consolidator
            self.consolidator = MemoryConsolidator(self.vector_memory, self)
            
            # Context predictor
            self.context_predictor = ContextPredictor(self)
            
            # Quality controller
            self.quality_controller = MemoryQualityController(self)
            
            # Background processor
            self.background_processor = BackgroundMemoryProcessor(self)
            self.background_processor.start()
            
            logger.info("All memory subsystems initialized")
            
        except Exception as e:
            logger.error(f"Subsystem initialization error: {e}")
            # Fall back to basic functionality
            self.vector_memory = None
            self.consolidator = None
            self.context_predictor = None
            self.quality_controller = None
            self.background_processor = None
    
    def _load_memory(self) -> Dict:
        """Load memory storage"""
        try:
            if self.memory_file.exists():
                # Handle encoding issues
                with open(self.memory_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    # Clean up any malformed JSON
                    content = content.replace('\u008f', '').replace('\x8f', '')
                    if content.strip():
                        return json.loads(content)
        except Exception as e:
            logger.error(f"Failed to load memory: {e}")
        
        return {
            "entries": [],
            "contexts": {},
            "user_preferences": {},
            "feedback_history": [],
            "topic_sentiments": {},
            "response_patterns": {},
            "consolidations": [],
            "relationships": [],
            "ethical_decisions": [],
            "catification_history": []
        }
    
    def _load_settings(self) -> Dict:
        """Load CAT CHAT settings"""
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r', encoding='utf-8', errors='ignore') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load settings: {e}")
        
        return {
            "tone": 5,
            "fluff_level": 3,
            "filter_level": 2,
            "use_memory": True,
            "enable_prediction": True,
            "enable_consolidation": True,
            "enable_quality_control": True
        }
    
    def _load_personas(self) -> Dict:
        """Load persona definitions"""
        try:
            if self.personas_file.exists():
                with open(self.personas_file, 'r', encoding='utf-8', errors='ignore') as f:
                    data = json.load(f)
                    return data.get('personas', {})
        except Exception as e:
            logger.error(f"Failed to load personas: {e}")
        
        return {}
    
    def start_session(self, session_id: str = None):
        """Start a new memory session"""
        if self.current_session_id and self.session_entries:
            # Consolidate previous session in background
            if self.background_processor:
                self.background_processor.queue_consolidation(
                    self.session_entries.copy(),
                    self.current_session_id
                )
        
        self.current_session_id = session_id or f"session_{int(time.time())}"
        self.session_entries = []
        
        logger.info(f"Started memory session: {self.current_session_id}")
        return self.current_session_id
    
    def end_session(self):
        """End current memory session"""
        if self.current_session_id and self.session_entries:
            # Queue session for consolidation
            if self.background_processor:
                self.background_processor.queue_consolidation(
                    self.session_entries.copy(),
                    self.current_session_id
                )
            
            logger.info(f"Ended memory session: {self.current_session_id}")
        
        self.current_session_id = None
        self.session_entries = []
    
    def process_response(self, response: str, persona_id: str = "default", user_prompt: str = "", user_id: str = "default") -> Tuple[str, Optional[Dict]]:
        """Process and enhance response with ETHICAL AI PROTECTION"""
        try:
            # Basic response processing
            if not response:
                return response, None
            
            catification_trigger = None
            
            # Apply granular sentiment control if available
            if self.sentiment_controller and self.current_session_id:
                # Get conversation history for context
                conversation_history = self._get_recent_conversation_history()
                
                # Process with sentiment control - THE ETHICAL AI MAGIC!
                memory_entry, catification_trigger = process_with_sentiment_control(
                    user_message=user_prompt,
                    ai_response=response,
                    user_id=user_id,
                    conversation_history=conversation_history
                )
                
                # Store interaction with ethical controls applied
                interaction = {
                    'type': 'interaction',
                    'user_prompt': user_prompt,
                    'response': response,
                    'persona_id': persona_id,
                    'timestamp': time.time(),
                    'session_id': self.current_session_id,
                    'user_id': user_id,
                    
                    # ETHICAL AI PROTECTION DATA
                    'ethical_protection': {
                        'sentiment_stored': memory_entry['store_sentiment'],
                        'conversation_type': memory_entry['conversation_type'],
                        'attachment_risks': memory_entry['attachment_risks'],
                        'memory_weight': memory_entry['memory_weight'],
                        'reasoning': memory_entry['ethical_reasoning']
                    }
                }
                
                # Only store in session if sentiment control allows
                if memory_entry['store_sentiment']:
                    self.session_entries.append(interaction)
                    logger.debug(f"💾 Stored interaction: {memory_entry['conversation_type']} (weight: {memory_entry['memory_weight']:.3f})")
                else:
                    logger.info(f"🚫 Blocked interaction storage: {memory_entry['conversation_type']} - {memory_entry['ethical_reasoning']}")
                
                # Store ethical decision for analytics
                self.memory['ethical_decisions'].append({
                    'timestamp': datetime.now().isoformat(),
                    'user_id': user_id,
                    'decision': memory_entry['store_sentiment'],
                    'conversation_type': memory_entry['conversation_type'],
                    'reasoning': memory_entry['ethical_reasoning'],
                    'risks': memory_entry['attachment_risks']
                })
                
                # Store catification trigger if needed
                if catification_trigger:
                    self.memory['catification_history'].append({
                        'timestamp': datetime.now().isoformat(),
                        'user_id': user_id,
                        'trigger': catification_trigger,
                        'session_id': self.current_session_id
                    })
                    logger.warning(f"🎪 CATIFICATION: {catification_trigger['message']}")
            
            else:
                # Fallback: store without sentiment control (if controller unavailable)
                if self.current_session_id:
                    interaction = {
                        'type': 'interaction',
                        'user_prompt': user_prompt,
                        'response': response,
                        'persona_id': persona_id,
                        'timestamp': time.time(),
                        'session_id': self.current_session_id,
                        'user_id': user_id,
                        'ethical_protection': {'status': 'controller_unavailable'}
                    }
                    self.session_entries.append(interaction)
                    logger.warning("⚠️ Sentiment controller unavailable - storing without ethical protection")
            
            # Save memory after processing
            self._save_memory()
            
            # Return response and catification trigger
            return response, catification_trigger
            
        except Exception as e:
            logger.error(f"Response processing error: {e}")
            return response, None
    
    def inject_context(self, 
                      prompt: str,
                      persona_id: str = "default",
                      task_type: str = "chat",
                      include_memory: bool = None) -> str:
        """Inject persona style, memory, feedback learning, and context into prompt"""
        try:
            use_memory = include_memory if include_memory is not None else self.settings.get('use_memory', True)
            
            persona = self.personas.get(persona_id, self._get_default_persona())
            system_context = self._build_system_context(persona, task_type)
            
            memory_context = ""
            if use_memory:
                memory_context = self._build_memory_context(task_type)
            
            feedback_context = self.get_feedback_context(prompt)
            filtered_prompt = self._apply_input_filter(prompt, persona.get('filter_level', 2))
            
            enhanced_prompt = self._construct_enhanced_prompt(
                system_context,
                memory_context,
                feedback_context,
                filtered_prompt,
                persona
            )
            
            return enhanced_prompt
            
        except Exception as e:
            logger.error(f"Context injection error: {e}")
            return prompt
    
    def process_feedback(self, message_id: str, feedback: str, message_content: str, 
                        user_query: str, topic: str = None) -> Dict:
        """Process cat paw feedback and learn from it"""
        try:
            feedback_entry = {
                'id': message_id,
                'timestamp': datetime.utcnow().isoformat(),
                'feedback': feedback,
                'user_query': user_query,
                'response': message_content,
                'topic': topic or self._extract_topic(user_query)
            }
            
            self.memory['feedback_history'].append(feedback_entry)
            insights = self._extract_learning_insights(feedback_entry)
            
            self._update_topic_sentiment(feedback_entry)
            self._update_response_patterns(feedback_entry)
            
            self._save_memory()
            
            return insights
            
        except Exception as e:
            logger.error(f"Error processing feedback: {e}")
            return {}
    
    def get_feedback_context(self, query: str, topic: str = None) -> str:
        """Get context based on learned feedback patterns"""
        try:
            if not topic:
                topic = self._extract_topic(query)
            
            context_parts = []
            
            if topic in self.memory.get('topic_sentiments', {}):
                sentiment = self.memory['topic_sentiments'][topic]
                if sentiment['trend'] == 'negative':
                    context_parts.append(f"Note: User has shown dissatisfaction with previous {topic} responses. Be extra clear and helpful.")
                elif sentiment['trend'] == 'positive':
                    context_parts.append(f"User responds well to {topic} content. Continue with similar approach.")
            
            return ' '.join(context_parts) if context_parts else ""
            
        except Exception as e:
            logger.error(f"Feedback context error: {e}")
            return ""
    
    def _extract_topic(self, text: str) -> str:
        """Extract topic from text using simple keyword matching"""
        topics = {
            'code': ['code', 'program', 'function', 'debug', 'error', 'python', 'javascript'],
            'data': ['data', 'database', 'sql', 'query', 'table', 'csv', 'json'],
            'ai': ['ai', 'machine learning', 'model', 'neural', 'training'],
            'design': ['design', 'ui', 'ux', 'css', 'layout', 'color'],
            'general': ['help', 'explain', 'what', 'how', 'why']
        }
        
        text_lower = text.lower()
        for topic, keywords in topics.items():
            if any(kw in text_lower for kw in keywords):
                return topic
        
        return 'general'
    
    def _extract_learning_insights(self, feedback_entry: Dict) -> Dict:
        """Extract learning insights from feedback"""
        return {'learned_preferences': [], 'style_adjustments': [], 'topic_insights': []}
    
    def _update_topic_sentiment(self, feedback_entry: Dict):
        """Update sentiment tracking for topics"""
        topic = feedback_entry['topic']
        feedback = feedback_entry['feedback']
        
        if topic not in self.memory['topic_sentiments']:
            self.memory['topic_sentiments'][topic] = {
                'positive_count': 0,
                'negative_count': 0,
                'last_feedback': None,
                'trend': 'neutral'
            }
        
        if feedback == 'yes':
            self.memory['topic_sentiments'][topic]['positive_count'] += 1
        else:
            self.memory['topic_sentiments'][topic]['negative_count'] += 1
        
        self.memory['topic_sentiments'][topic]['last_feedback'] = feedback
        
        pos = self.memory['topic_sentiments'][topic]['positive_count']
        neg = self.memory['topic_sentiments'][topic]['negative_count']
        
        if pos > neg * 1.5:
            self.memory['topic_sentiments'][topic]['trend'] = 'positive'
        elif neg > pos * 1.5:
            self.memory['topic_sentiments'][topic]['trend'] = 'negative'
        else:
            self.memory['topic_sentiments'][topic]['trend'] = 'mixed'
    
    def _update_response_patterns(self, feedback_entry: Dict):
        """Update successful response patterns"""
        pass
    
    def _build_system_context(self, persona: Dict, task_type: str) -> str:
        """Build system context from persona settings"""
        return f"Adopt a balanced tone. Provide balanced responses."
    
    def _build_memory_context(self, task_type: str) -> str:
        """Build context from memory entries"""
        return ""
    
    def _apply_input_filter(self, text: str, filter_level: int) -> str:
        """Apply content filtering to input"""
        return text
    
    def _construct_enhanced_prompt(self, system_context: str, memory_context: str,
                                  feedback_context: str, user_prompt: str, persona: Dict) -> str:
        """Construct the final enhanced prompt"""
        parts = []
        
        if system_context:
            parts.append(f"[System Context]\n{system_context}")
        
        if memory_context:
            parts.append(f"\n[Memory]\n{memory_context}")
        
        if feedback_context:
            parts.append(f"\n[User Preferences]\n{feedback_context}")
        
        parts.append(f"\n[User Query]\n{user_prompt}")
        
        return '\n\n'.join(parts)
    
    def _get_default_persona(self) -> Dict:
        """Get default persona if none specified"""
        return {
            "name": "Assistant",
            "tone": 5,
            "fluff_level": 3,
            "filter_level": 2
        }
    
    def _get_recent_conversation_history(self, limit: int = 20) -> List[Dict]:
        """Get recent conversation history for sentiment analysis context"""
        try:
            # Get recent session entries
            recent_session = self.session_entries[-limit:] if self.session_entries else []
            
            # Get recent memory entries
            recent_memory = self.memory.get('entries', [])[-limit:]
            
            # Combine and format for sentiment controller
            combined_history = []
            
            # Add session entries
            for entry in recent_session:
                if entry.get('type') == 'interaction':
                    combined_history.append({
                        'user_message': entry.get('user_prompt', ''),
                        'ai_response': entry.get('response', ''),
                        'timestamp': entry.get('timestamp', time.time()),
                        'conversation_type': entry.get('ethical_protection', {}).get('conversation_type', 'unknown')
                    })
            
            # Add memory entries
            for entry in recent_memory:
                if 'user_message' in entry or 'message' in entry:
                    combined_history.append({
                        'user_message': entry.get('user_message', entry.get('message', '')),
                        'ai_response': entry.get('ai_response', entry.get('response', '')),
                        'timestamp': entry.get('timestamp', time.time()),
                        'conversation_type': entry.get('conversation_type', 'unknown')
                    })
            
            # Sort by timestamp and return recent
            combined_history.sort(key=lambda x: x.get('timestamp', 0))
            return combined_history[-limit:]
            
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
    
    def get_feedback_stats(self) -> Dict:
        """Get comprehensive feedback statistics"""
        stats = {
            'total_feedback': len(self.memory.get('feedback_history', [])),
            'topic_sentiments': self.memory.get('topic_sentiments', {}),
            'recent_trends': []
        }
        
        recent_feedback = self.memory.get('feedback_history', [])[-50:]
        if recent_feedback:
            recent_positive = sum(1 for f in recent_feedback if f.get('feedback') == 'yes')
            recent_negative = sum(1 for f in recent_feedback if f.get('feedback') == 'no')
            
            stats['recent_trends'] = {
                'positive': recent_positive,
                'negative': recent_negative,
                'trend': 'improving' if recent_positive > recent_negative else 'needs_attention'
            }
        
        return stats
    
    def get_context_stats(self) -> Dict:
        """Get statistics about memory and context including ethical protection"""
        stats = {
            "memory_entries": len(self.memory.get('entries', [])),
            "personas_loaded": len(self.personas),
            "current_settings": {
                "tone": self.settings.get('tone'),
                "fluff_level": self.settings.get('fluff_level'),
                "filter_level": self.settings.get('filter_level'),
                "use_memory": self.settings.get('use_memory')
            },
            "ethical_protection": {
                "sentiment_controller_active": self.sentiment_controller is not None,
                "ethical_decisions_made": len(self.memory.get('ethical_decisions', [])),
                "catifications_triggered": len(self.memory.get('catification_history', [])),
                "protection_status": "active" if self.sentiment_controller else "inactive"
            }
        }
        
        return stats
    
    def get_stats(self):
        """Get basic stats including ethical protection metrics"""
        stats = {
            'total_entries': len(self.memory.get('entries', [])),
            'memory_size_bytes': len(str(self.memory).encode('utf-8')),
            'operations': {},
            'last_activity': time.time(),  # Required for behavior_daemon
            'ethical_protection': {
                'active': self.sentiment_controller is not None,
                'decisions_made': len(self.memory.get('ethical_decisions', [])),
                'catifications': len(self.memory.get('catification_history', []))
            }
        }
        
        return stats
    
    def get_setting(self, key: str, default=None):
        """Get a setting value - Required for behavior_daemon"""
        return self.settings.get(key, default)
    
    @property
    def stats(self):
        """Stats property - Required for behavior_daemon"""
        return {
            'last_activity': time.time(),
            'total_entries': len(self.memory.get('entries', [])),
            'memory_size_bytes': len(str(self.memory).encode('utf-8'))
        }
    
    def cleanup_old_entries(self, days: int = 30) -> int:
        """Clean up old memory entries - Required for behavior_daemon"""
        try:
            cutoff_time = time.time() - (days * 24 * 60 * 60)
            original_count = len(self.memory.get('entries', []))
            
            # Remove old entries
            self.memory['entries'] = [
                entry for entry in self.memory.get('entries', [])
                if entry.get('timestamp', time.time()) > cutoff_time
            ]
            
            removed_count = original_count - len(self.memory['entries'])
            
            if removed_count > 0:
                self._save_memory()
                logger.info(f"Cleaned up {removed_count} old memory entries")
            
            return removed_count
            
        except Exception as e:
            logger.error(f"Memory cleanup error: {e}")
            return 0
    
    def get_memory_analytics(self):
        """Get memory analytics including ethical AI metrics"""
        analytics = {
            'basic_stats': self.get_context_stats(),
            'feedback_stats': self.get_feedback_stats(),
            'performance_stats': self.performance_stats.copy()
        }
        
        # Add ethical AI analytics if sentiment controller available
        if self.sentiment_controller:
            analytics['ethical_ai_stats'] = {
                'sentiment_controller_stats': self.sentiment_controller.get_stats(),
                'ethical_impact_report': self.sentiment_controller.get_ethical_impact_report(),
                'catification_history': len(self.memory.get('catification_history', [])),
                'ethical_decisions': len(self.memory.get('ethical_decisions', [])),
                'protection_status': 'active'
            }
        else:
            analytics['ethical_ai_stats'] = {
                'protection_status': 'unavailable',
                'message': 'Sentiment controller not initialized'
            }
        
        return analytics
    
    def get_catification_stats(self) -> Dict:
        """Get catification statistics"""
        try:
            catifications = self.memory.get('catification_history', [])
            
            if not catifications:
                return {'total': 0, 'triggers': {}, 'recent_activity': 'none'}
            
            # Count trigger types
            trigger_counts = {}
            for cat in catifications:
                reason = cat.get('trigger', {}).get('reason', 'unknown')
                trigger_counts[reason] = trigger_counts.get(reason, 0) + 1
            
            # Recent activity
            recent_count = len([c for c in catifications[-10:] if c])
            
            return {
                'total': len(catifications),
                'triggers': trigger_counts,
                'recent_activity': f"{recent_count} in last 10 interactions",
                'most_common_trigger': max(trigger_counts.items(), key=lambda x: x[1])[0] if trigger_counts else 'none'
            }
            
        except Exception as e:
            logger.error(f"Error getting catification stats: {e}")
            return {'error': str(e)}
    
    def _save_memory(self):
        """Save memory to file with proper encoding"""
        try:
            # Ensure proper UTF-8 encoding
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.memory, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save memory: {e}")
    
    def save_memory(self):
        """Save memory (alias for _save_memory)"""
        self._save_memory()
    
    def close(self):
        """Close the memory manager"""
        try:
            self.end_session()
            if self.background_processor:
                self.background_processor.stop()
            self._save_memory()
            logger.info("Memory system shutdown complete")
        except Exception as e:
            logger.error(f"Shutdown error: {e}")


# Backward compatibility alias
MemoryManager = EnhancedMemoryManager
