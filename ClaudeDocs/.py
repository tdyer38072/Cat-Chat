#!/usr/bin/env python3
"""
CAT CHAT Memory Support Classes
Purpose: Supporting classes for enhanced memory system
Version: 1.0 - Context Prediction, Quality Control, Background Processing
"""

import time
import logging
import threading
import queue
from typing import Dict, List, Optional, Any, Tuple
from collections import defaultdict, deque
from datetime import datetime, timedelta
import json
import numpy as np

logger = logging.getLogger(__name__)

class ContextPredictor:
    """Predictive context loading system"""
    
    def __init__(self, memory_manager):
        self.memory_manager = memory_manager
        
        # Prediction models
        self.topic_transitions = defaultdict(lambda: defaultdict(int))
        self.query_patterns = defaultdict(list)
        self.context_successes = defaultdict(float)
        
        # Performance tracking
        self.predictions_made = 0
        self.predictions_successful = 0
        
        logger.info("Context Predictor initialized")
    
    def predict_context_needs(self, current_query: str, task_type: str) -> List[str]:
        """Predict what context might be needed for the current query"""
        try:
            predictions = []
            
            # Extract current topic
            current_topic = self.memory_manager._extract_topic(current_query)
            
            # Predict based on topic transitions
            topic_predictions = self._predict_from_topic_transitions(current_topic)
            predictions.extend(topic_predictions)
            
            # Predict based on query patterns
            pattern_predictions = self._predict_from_query_patterns(current_query, task_type)
            predictions.extend(pattern_predictions)
            
            # Predict based on session context
            session_predictions = self._predict_from_session_context(current_query)
            predictions.extend(session_predictions)
            
            # Remove duplicates and rank by confidence
            unique_predictions = list(dict.fromkeys(predictions))
            ranked_predictions = self._rank_predictions(unique_predictions, current_query)
            
            self.predictions_made += 1
            
            return ranked_predictions[:5]  # Top 5 predictions
            
        except Exception as e:
            logger.error(f"Context prediction error: {e}")
            return []
    
    def _predict_from_topic_transitions(self, current_topic: str) -> List[str]:
        """Predict based on historical topic transitions"""
        predictions = []
        
        if current_topic in self.topic_transitions:
            # Get most common next topics
            next_topics = self.topic_transitions[current_topic]
            sorted_topics = sorted(next_topics.items(), key=lambda x: x[1], reverse=True)
            
            for next_topic, count in sorted_topics[:3]:
                if count > 1:  # Only if seen multiple times
                    predictions.append(f"Information about {next_topic}")
        
        return predictions
    
    def _predict_from_query_patterns(self, query: str, task_type: str) -> List[str]:
        """Predict based on similar query patterns"""
        predictions = []
        
        query_type = self.memory_manager._classify_query_type(query)
        pattern_key = f"{query_type}_{task_type}"
        
        if pattern_key in self.query_patterns:
            similar_queries = self.query_patterns[pattern_key]
            
            # Find queries with similar keywords
            query_words = set(query.lower().split())
            
            for past_query_data in similar_queries[-10:]:  # Last 10 similar queries
                past_words = set(past_query_data['query'].lower().split())
                overlap = len(query_words.intersection(past_words))
                
                if overlap >= 2:  # Significant overlap
                    # Predict what context was useful for this past query
                    useful_context = past_query_data.get('useful_context', [])
                    predictions.extend(useful_context)
        
        return predictions
    
    def _predict_from_session_context(self, query: str) -> List[str]:
        """Predict based on current session context"""
        predictions = []
        
        if not self.memory_manager.session_entries:
            return predictions
        
        # Analyze session flow
        recent_topics = []
        recent_queries = []
        
        for entry in list(self.memory_manager.session_entries)[-5:]:
            if entry.get('type') == 'user_input':
                recent_queries.append(entry.get('text', ''))
                topic = self.memory_manager._extract_topic(entry.get('text', ''))
                if topic:
                    recent_topics.append(topic)
        
        # Predict follow-up context
        if recent_topics:
            current_topic = self.memory_manager._extract_topic(query)
            
            # If asking about same topic, might need deeper info
            if current_topic in recent_topics:
                predictions.append(f"Advanced details about {current_topic}")
                predictions.append(f"Examples related to {current_topic}")
            
            # If switching topics, might need comparison
            elif current_topic not in recent_topics and recent_topics:
                last_topic = recent_topics[-1]
                predictions.append(f"Comparison between {current_topic} and {last_topic}")
        
        # Predict based on query progression
        if len(recent_queries) >= 2:
            if any(word in query.lower() for word in ['how', 'what', 'why']):
                predictions.append("Step-by-step explanation")
                predictions.append("Practical examples")
        
        return predictions
    
    def _rank_predictions(self, predictions: List[str], query: str) -> List[str]:
        """Rank predictions by confidence/relevance"""
        if not predictions:
            return []
        
        scored_predictions = []
        
        for prediction in predictions:
            score = 0.5  # Base score
            
            # Boost score based on query keywords
            query_words = query.lower().split()
            pred_words = prediction.lower().split()
            
            overlap = len(set(query_words).intersection(set(pred_words)))
            score += overlap * 0.1
            
            # Boost based on historical success
            if prediction in self.context_successes:
                score += self.context_successes[prediction] * 0.2
            
            scored_predictions.append((prediction, score))
        
        # Sort by score and return predictions
        scored_predictions.sort(key=lambda x: x[1], reverse=True)
        return [pred for pred, _ in scored_predictions]
    
    def learn_from_feedback(self, feedback_entry: Dict, insights: Dict):
        """Learn from user feedback to improve predictions"""
        try:
            query = feedback_entry.get('user_query', '')
            topic = feedback_entry.get('topic', '')
            feedback = feedback_entry.get('feedback', '')
            
            # Update topic transitions
            if hasattr(self.memory_manager, 'session_entries') and self.memory_manager.session_entries:
                recent_topics = []
                for entry in list(self.memory_manager.session_entries)[-3:]:
                    if entry.get('type') == 'user_input':
                        prev_topic = self.memory_manager._extract_topic(entry.get('text', ''))
                        if prev_topic:
                            recent_topics.append(prev_topic)
                
                # Learn topic transition patterns
                for prev_topic in recent_topics:
                    if prev_topic != topic:
                        self.topic_transitions[prev_topic][topic] += 1
            
            # Update query patterns
            query_type = self.memory_manager._classify_query_type(query)
            task_type = feedback_entry.get('task_type', 'chat')
            pattern_key = f"{query_type}_{task_type}"
            
            query_data = {
                'query': query,
                'topic': topic,
                'feedback': feedback,
                'timestamp': time.time(),
                'useful_context': []
            }
            
            # If positive feedback, mark any predicted context as useful
            if feedback == 'yes' and 'predicted_context_needs' in insights:
                query_data['useful_context'] = insights['predicted_context_needs']
                
                # Update success rates
                for context in insights['predicted_context_needs']:
                    self.context_successes[context] = (
                        self.context_successes[context] * 0.9 + 0.8 * 0.1
                    )  # Exponential moving average
                
                self.predictions_successful += 1
            
            elif feedback == 'no':
                # Reduce success rates for any predicted context
                if 'predicted_context_needs' in insights:
                    for context in insights['predicted_context_needs']:
                        self.context_successes[context] = (
                            self.context_successes[context] * 0.9 + 0.2 * 0.1
                        )
            
            self.query_patterns[pattern_key].append(query_data)
            
            # Keep only recent patterns (last 100 per pattern)
            if len(self.query_patterns[pattern_key]) > 100:
                self.query_patterns[pattern_key] = self.query_patterns[pattern_key][-100:]
            
        except Exception as e:
            logger.error(f"Prediction learning error: {e}")
    
    def get_prediction_stats(self) -> Dict:
        """Get prediction accuracy statistics"""
        return {
            'predictions_made': self.predictions_made,
            'predictions_successful': self.predictions_successful,
            'accuracy_rate': (
                self.predictions_successful / self.predictions_made 
                if self.predictions_made > 0 else 0
            ),
            'topic_transitions_learned': len(self.topic_transitions),
            'query_patterns_learned': len(self.query_patterns),
            'context_success_rates': dict(self.context_successes)
        }


class MemoryQualityController:
    """Memory quality control and contradiction detection"""
    
    def __init__(self, memory_manager):
        self.memory_manager = memory_manager
        
        # Quality metrics
        self.quality_scores = defaultdict(float)
        self.contradiction_history = []
        self.quality_alerts = []
        
        # Thresholds
        self.contradiction_threshold = 0.8
        self.quality_degradation_threshold = 0.3
        
        logger.info("Memory Quality Controller initialized")
    
    def process_feedback(self, feedback_entry: Dict, insights: Dict):
        """Process feedback for quality control"""
        try:
            topic = feedback_entry.get('topic', '')
            feedback = feedback_entry.get('feedback', '')
            
            # Update quality scores
            if feedback == 'yes':
                self.quality_scores[topic] = min(1.0, self.quality_scores[topic] + 0.1)
            else:
                self.quality_scores[topic] = max(0.0, self.quality_scores[topic] - 0.15)
            
            # Check for quality degradation
            if self.quality_scores[topic] < self.quality_degradation_threshold:
                self.quality_alerts.append({
                    'type': 'quality_degradation',
                    'topic': topic,
                    'score': self.quality_scores[topic],
                    'timestamp': time.time(),
                    'recommendation': f"Review {topic} responses for quality issues"
                })
            
            # Detect potential memory issues
            self._detect_memory_issues(feedback_entry, insights)
            
        except Exception as e:
            logger.error(f"Quality control processing error: {e}")
    
    def _detect_memory_issues(self, feedback_entry: Dict, insights: Dict):
        """Detect various memory-related issues"""
        try:
            # Check for inconsistent responses
            if feedback_entry.get('feedback') == 'no':
                topic = feedback_entry.get('topic', '')
                query = feedback_entry.get('user_query', '')
                
                # Look for similar past queries with positive feedback
                similar_memories = self.memory_manager.vector_memory.search_hybrid(
                    query_text=query,
                    top_k=5
                )
                
                positive_similar = [
                    m for m in similar_memories 
                    if m.get('metadata', {}).get('feedback') == 'yes'
                ]
                
                if positive_similar:
                    self.quality_alerts.append({
                        'type': 'inconsistent_quality',
                        'topic': topic,
                        'issue': 'Similar queries had positive feedback before',
                        'timestamp': time.time(),
                        'recommendation': 'Review response consistency for this topic'
                    })
            
            # Check for missing context
            if 'quality_indicators' in insights:
                for indicator in insights['quality_indicators']:
                    if 'missing' in indicator or 'lack' in indicator:
                        self.quality_alerts.append({
                            'type': 'missing_context',
                            'indicator': indicator,
                            'timestamp': time.time(),
                            'recommendation': 'Improve context loading for similar queries'
                        })
        
        except Exception as e:
            logger.error(f"Memory issue detection error: {e}")
    
    def resolve_contradictions(self, contradictions: List[Dict]) -> List[Dict]:
        """Resolve detected memory contradictions"""
        resolved = []
        
        try:
            for contradiction in contradictions:
                memory1 = contradiction['memory_1']
                memory2 = contradiction['memory_2']
                
                # Determine which memory to keep based on various factors
                resolution = self._resolve_single_contradiction(memory1, memory2, contradiction)
                
                if resolution:
                    resolved.append(resolution)
                    
                    # Update contradiction history
                    self.contradiction_history.append({
                        'contradiction': contradiction,
                        'resolution': resolution,
                        'timestamp': time.time()
                    })
        
        except Exception as e:
            logger.error(f"Contradiction resolution error: {e}")
        
        return resolved
    
    def _resolve_single_contradiction(self, memory1: Dict, memory2: Dict, 
                                    contradiction: Dict) -> Optional[Dict]:
        """Resolve a single contradiction between two memories"""
        try:
            # Factors for resolution decision
            factors = {
                'recency': 0,
                'importance': 0,
                'access_count': 0,
                'confidence': 0
            }
            
            # Compare recency (newer is generally better)
            time1 = memory1.get('created_at', 0)
            time2 = memory2.get('created_at', 0)
            factors['recency'] = 1 if time2 > time1 else -1
            
            # Compare importance
            imp1 = memory1.get('importance', 0.5)
            imp2 = memory2.get('importance', 0.5)
            factors['importance'] = 1 if imp2 > imp1 else -1 if imp1 > imp2 else 0
            
            # Compare access patterns
            access1 = memory1.get('access_count', 0)
            access2 = memory2.get('access_count', 0)
            factors['access_count'] = 1 if access2 > access1 else -1 if access1 > access2 else 0
            
            # Compare confidence if available
            conf1 = memory1.get('metadata', {}).get('confidence', 0.5)
            conf2 = memory2.get('metadata', {}).get('confidence', 0.5)
            factors['confidence'] = 1 if conf2 > conf1 else -1 if conf1 > conf2 else 0
            
            # Make decision based on weighted factors
            weights = {'recency': 0.4, 'importance': 0.3, 'access_count': 0.2, 'confidence': 0.1}
            score = sum(factors[factor] * weights[factor] for factor in factors)
            
            if score > 0.1:  # Keep memory2, mark memory1 as superseded
                return {
                    'action': 'supersede',
                    'keep_memory': memory2['id'],
                    'supersede_memory': memory1['id'],
                    'reason': 'Higher overall quality score',
                    'factors': factors,
                    'score': score
                }
            elif score < -0.1:  # Keep memory1, mark memory2 as superseded
                return {
                    'action': 'supersede',
                    'keep_memory': memory1['id'],
                    'supersede_memory': memory2['id'],
                    'reason': 'Higher overall quality score',
                    'factors': factors,
                    'score': score
                }
            else:  # Too close to call, mark both as conflicting
                return {
                    'action': 'mark_conflict',
                    'memory_1': memory1['id'],
                    'memory_2': memory2['id'],
                    'reason': 'Unable to determine definitive resolution',
                    'factors': factors,
                    'score': score
                }
        
        except Exception as e:
            logger.error(f"Single contradiction resolution error: {e}")
            return None
    
    def suggest_system_improvements(self) -> List[Dict]:
        """Suggest improvements to the memory system"""
        suggestions = []
        
        try:
            # Analyze quality trends
            low_quality_topics = [
                topic for topic, score in self.quality_scores.items()
                if score < 0.4
            ]
            
            if low_quality_topics:
                suggestions.append({
                    'type': 'topic_quality_improvement',
                    'topics': low_quality_topics,
                    'suggestion': 'Focus on improving responses for these topics',
                    'priority': 'high'
                })
            
            # Analyze contradiction patterns
            if len(self.contradiction_history) > 10:
                recent_contradictions = self.contradiction_history[-10:]
                common_types = defaultdict(int)
                
                for item in recent_contradictions:
                    contradiction_type = item['contradiction'].get('contradiction_type', 'unknown')
                    common_types[contradiction_type] += 1
                
                most_common = max(common_types.items(), key=lambda x: x[1])
                if most_common[1] > 3:
                    suggestions.append({
                        'type': 'contradiction_pattern',
                        'pattern': most_common[0],
                        'frequency': most_common[1],
                        'suggestion': f'Implement specific handling for {most_common[0]} contradictions',
                        'priority': 'medium'
                    })
            
            # Check for memory bloat
            vector_stats = self.memory_manager.vector_memory.get_memory_analytics()
            total_vectors = vector_stats.get('total_vectors', 0)
            
            if total_vectors > 50000:
                suggestions.append({
                    'type': 'memory_optimization',
                    'current_size': total_vectors,
                    'suggestion': 'Consider aggressive cleanup of low-importance memories',
                    'priority': 'medium'
                })
            
            # Check prediction accuracy
            prediction_stats = self.memory_manager.context_predictor.get_prediction_stats()
            accuracy = prediction_stats.get('accuracy_rate', 0)
            
            if accuracy < 0.6:
                suggestions.append({
                    'type': 'prediction_improvement',
                    'current_accuracy': accuracy,
                    'suggestion': 'Tune prediction algorithms or collect more training data',
                    'priority': 'low'
                })
        
        except Exception as e:
            logger.error(f"System improvement suggestion error: {e}")
        
        return suggestions
    
    def get_quality_stats(self) -> Dict:
        """Get quality control statistics"""
        return {
            'quality_scores': dict(self.quality_scores),
            'contradictions_detected': len(self.contradiction_history),
            'quality_alerts': len(self.quality_alerts),
            'recent_alerts': [
                alert for alert in self.quality_alerts
                if time.time() - alert['timestamp'] < 86400  # Last 24 hours
            ],
            'avg_quality_score': (
                sum(self.quality_scores.values()) / len(self.quality_scores)
                if self.quality_scores else 0
            )
        }


class BackgroundMemoryProcessor:
    """Background processor for memory operations"""
    
    def __init__(self, memory_manager):
        self.memory_manager = memory_manager
        self.running = False
        self.thread = None
        
        # Task queues
        self.consolidation_queue = queue.Queue()
        self.optimization_queue = queue.Queue()
        self.analysis_queue = queue.Queue()
        
        logger.info("Background Memory Processor initialized")
    
    def start(self):
        """Start background processing"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._background_loop, daemon=True)
            self.thread.start()
            logger.info("Background memory processing started")
    
    def stop(self):
        """Stop background processing"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("Background memory processing stopped")
    
    def queue_consolidation(self, session_data: List[Dict], session_id: str):
        """Queue session consolidation task"""
        self.consolidation_queue.put({
            'type': 'session_consolidation',
            'session_data': session_data,
            'session_id': session_id,
            'timestamp': time.time()
        })
    
    def queue_optimization(self, optimization_type: str = 'standard'):
        """Queue memory optimization task"""
        self.optimization_queue.put({
            'type': optimization_type,
            'timestamp': time.time()
        })
    
    def queue_analysis(self, analysis_type: str, data: Any = None):
        """Queue analysis task"""
        self.analysis_queue.put({
            'type': analysis_type,
            'data': data,
            'timestamp': time.time()
        })
    
    def _background_loop(self):
        """Main background processing loop"""
        while self.running:
            try:
                # Process consolidation tasks
                self._process_consolidation_queue()
                
                # Process optimization tasks
                self._process_optimization_queue()
                
                # Process analysis tasks
                self._process_analysis_queue()
                
                # Periodic maintenance
                self._periodic_maintenance()
                
                # Sleep to avoid busy waiting
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Background processing error: {e}")
                time.sleep(5)  # Longer sleep on error
    
    def _process_consolidation_queue(self):
        """Process consolidation tasks"""
        try:
            while not self.consolidation_queue.empty():
                task = self.consolidation_queue.get_nowait()
                
                if task['type'] == 'session_consolidation':
                    result = self.memory_manager.consolidator.consolidate_session(
                        task['session_data'],
                        task['session_id']
                    )
                    
                    if result:
                        self.memory_manager.performance_stats['consolidations_created'] += 1
                        logger.info(f"Background consolidation completed: {task['session_id']}")
        
        except queue.Empty:
            pass
        except Exception as e:
            logger.error(f"Consolidation processing error: {e}")
    
    def _process_optimization_queue(self):
        """Process optimization tasks"""
        try:
            while not self.optimization_queue.empty():
                task = self.optimization_queue.get_nowait()
                
                if task['type'] == 'standard':
                    # Standard memory optimization
                    self.memory_manager.vector_memory.optimize_memory(
                        max_vectors=100000,
                        importance_threshold=0.3
                    )
                    logger.info("Background memory optimization completed")
                
                elif task['type'] == 'aggressive':
                    # More aggressive cleanup
                    self.memory_manager.vector_memory.optimize_memory(
                        max_vectors=50000,
                        importance_threshold=0.5
                    )
                    logger.info("Aggressive background optimization completed")
        
        except queue.Empty:
            pass
        except Exception as e:
            logger.error(f"Optimization processing error: {e}")
    
    def _process_analysis_queue(self):
        """Process analysis tasks"""
        try:
            while not self.analysis_queue.empty():
                task = self.analysis_queue.get_nowait()
                
                if task['type'] == 'contradiction_detection':
                    contradictions = self.memory_manager.consolidator.detect_memory_contradictions()
                    if contradictions:
                        resolved = self.memory_manager.quality_controller.resolve_contradictions(contradictions)
                        logger.info(f"Background contradiction analysis: {len(contradictions)} found, {len(resolved)} resolved")
                
                elif task['type'] == 'quality_analysis':
                    suggestions = self.memory_manager.quality_controller.suggest_system_improvements()
                    if suggestions:
                        logger.info(f"Background quality analysis: {len(suggestions)} improvement suggestions")
        
        except queue.Empty:
            pass
        except Exception as e:
            logger.error(f"Analysis processing error: {e}")
    
    def _periodic_maintenance(self):
        """Perform periodic maintenance tasks"""
        try:
            current_time = time.time()
            
            # Run different maintenance tasks at different intervals
            if not hasattr(self, '_last_cleanup') or current_time - self._last_cleanup > 3600:  # Every hour
                self.queue_optimization('standard')
                self._last_cleanup = current_time
            
            if not hasattr(self, '_last_contradiction_check') or current_time - self._last_contradiction_check > 7200:  # Every 2 hours
                self.queue_analysis('contradiction_detection')
                self._last_contradiction_check = current_time
            
            if not hasattr(self, '_last_quality_check') or current_time - self._last_quality_check > 14400:  # Every 4 hours
                self.queue_analysis('quality_analysis')
                self._last_quality_check = current_time
            
            # Save cache periodically
            if not hasattr(self, '_last_cache_save') or current_time - self._last_cache_save > 1800:  # Every 30 minutes
                self.memory_manager.vector_memory.cache.save_cache()
                self._last_cache_save = current_time
        
        except Exception as e:
            logger.error(f"Periodic maintenance error: {e}")


# Backward compatibility - keep original MemoryManager as alias
MemoryManager = EnhancedMemoryManager