#!/usr/bin/env python3
"""
CAT CHAT Memory Consolidator
Purpose: Memory consolidation, relationship detection, and contradiction resolution
Version: 1.0 - Complete implementation
"""

import time
import logging
import threading
from typing import Dict, List, Optional, Any, Tuple
from collections import defaultdict, deque
from datetime import datetime, timedelta
import json
import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

class MemoryConsolidator:
    """Advanced memory consolidation system"""
    
    def __init__(self, memory_manager):
        self.memory_manager = memory_manager
        
        # Consolidation tracking
        self.consolidation_history = []
        self.relationship_cache = {}
        self.consolidation_candidates = deque(maxlen=1000)
        
        # Performance tracking
        self.consolidations_created = 0
        self.relationships_detected = 0
        self.contradictions_resolved = 0
        
        logger.info("Memory Consolidator initialized")
    
    def consolidate_session(self, session_data: List[Dict], session_id: str) -> Optional[Dict]:
        """Consolidate session data into long-term memory"""
        try:
            if not session_data:
                return None
            
            # Extract key insights from session
            insights = self._extract_session_insights(session_data)
            if not insights:
                return None
            
            # Create consolidation entry
            consolidation = {
                'id': f"consolidation_{session_id}_{int(time.time())}",
                'type': 'session_consolidation',
                'session_id': session_id,
                'created_at': time.time(),
                'insights': insights,
                'source_entries': [entry.get('id') for entry in session_data if entry.get('id')],
                'importance': self._calculate_consolidation_importance(insights),
                'metadata': {
                    'session_length': len(session_data),
                    'topics_covered': insights.get('topics', []),
                    'consolidation_type': insights.get('primary_type', 'general'),
                    'confidence': insights.get('confidence', 0.7)
                }
            }
            
            # Store consolidation
            success = self.memory_manager.add_memory_entry(consolidation)
            if success:
                self.consolidations_created += 1
                self.consolidation_history.append(consolidation)
                
                # Update relationships
                self._update_memory_relationships(consolidation)
                
                logger.info(f"Session consolidation created: {consolidation['id']}")
                return consolidation
            
        except Exception as e:
            logger.error(f"Session consolidation error: {e}")
        
        return None
    
    def _extract_session_insights(self, session_data: List[Dict]) -> Dict:
        """Extract meaningful insights from session data"""
        insights = {
            'topics': [],
            'key_facts': [],
            'user_preferences': [],
            'problem_solutions': [],
            'confidence': 0.0,
            'primary_type': 'general'
        }
        
        try:
            # Track topics and themes
            topic_counts = defaultdict(int)
            fact_candidates = []
            preference_indicators = []
            
            for entry in session_data:
                if entry.get('type') == 'user_input':
                    text = entry.get('text', '')
                    topic = self.memory_manager._extract_topic(text)
                    topic_counts[topic] += 1
                    
                    # Look for preference indicators
                    if any(word in text.lower() for word in ['i like', 'i prefer', 'i want', 'i need']):
                        preference_indicators.append(text)
                
                elif entry.get('type') == 'ai_response':
                    # Extract factual statements
                    text = entry.get('text', '')
                    if self._contains_factual_info(text):
                        fact_candidates.append(text)
                
                elif entry.get('type') == 'feedback' and entry.get('feedback') == 'yes':
                    # Positive feedback indicates valuable content
                    context = entry.get('context', '')
                    if context:
                        fact_candidates.append(context)
            
            # Determine primary topic
            if topic_counts:
                primary_topic = max(topic_counts.items(), key=lambda x: x[1])[0]
                insights['topics'] = [primary_topic] + [t for t, _ in sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:3] if t != primary_topic]
                insights['primary_type'] = primary_topic
            
            # Extract key facts
            insights['key_facts'] = self._extract_key_facts(fact_candidates)
            
            # Extract preferences
            insights['user_preferences'] = self._extract_preferences(preference_indicators)
            
            # Calculate confidence
            insights['confidence'] = self._calculate_insight_confidence(insights, session_data)
            
            # Only return if we have meaningful insights
            if insights['topics'] or insights['key_facts'] or insights['user_preferences']:
                return insights
            
        except Exception as e:
            logger.error(f"Insight extraction error: {e}")
        
        return {}
    
    def _contains_factual_info(self, text: str) -> bool:
        """Check if text contains factual information worth preserving"""
        factual_indicators = [
            'according to', 'research shows', 'studies indicate',
            'the formula is', 'the answer is', 'the solution is',
            'this means', 'in other words', 'specifically',
            'for example', 'such as', 'including'
        ]
        
        text_lower = text.lower()
        return any(indicator in text_lower for indicator in factual_indicators)
    
    def _extract_key_facts(self, candidates: List[str]) -> List[str]:
        """Extract key facts from candidate texts"""
        facts = []
        
        for candidate in candidates:
            # Simple fact extraction - look for complete sentences with factual content
            sentences = candidate.split('.')
            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) > 20 and self._is_factual_sentence(sentence):
                    facts.append(sentence)
        
        # Remove duplicates and limit
        unique_facts = list(dict.fromkeys(facts))
        return unique_facts[:5]
    
    def _is_factual_sentence(self, sentence: str) -> bool:
        """Determine if a sentence contains factual information"""
        factual_patterns = [
            'is', 'are', 'was', 'were', 'can', 'will', 'should',
            'means', 'refers to', 'allows', 'enables', 'provides'
        ]
        
        sentence_lower = sentence.lower()
        return any(pattern in sentence_lower for pattern in factual_patterns)
    
    def _extract_preferences(self, indicators: List[str]) -> List[str]:
        """Extract user preferences from indicator texts"""
        preferences = []
        
        for indicator in indicators:
            # Extract the preference part
            indicator_lower = indicator.lower()
            for prefix in ['i like', 'i prefer', 'i want', 'i need']:
                if prefix in indicator_lower:
                    start_idx = indicator_lower.find(prefix) + len(prefix)
                    preference = indicator[start_idx:].strip()
                    if preference and len(preference) > 3:
                        preferences.append(preference)
                    break
        
        return list(dict.fromkeys(preferences))[:3]
    
    def _calculate_insight_confidence(self, insights: Dict, session_data: List[Dict]) -> float:
        """Calculate confidence in extracted insights"""
        confidence = 0.5  # Base confidence
        
        # Boost for multiple data points
        if len(session_data) > 10:
            confidence += 0.2
        
        # Boost for multiple topics
        if len(insights.get('topics', [])) > 1:
            confidence += 0.1
        
        # Boost for positive feedback
        positive_feedback = sum(1 for entry in session_data 
                               if entry.get('type') == 'feedback' and entry.get('feedback') == 'yes')
        if positive_feedback > 0:
            confidence += min(0.2, positive_feedback * 0.05)
        
        # Boost for factual content
        if insights.get('key_facts'):
            confidence += min(0.1, len(insights['key_facts']) * 0.02)
        
        return min(1.0, confidence)
    
    def _calculate_consolidation_importance(self, insights: Dict) -> float:
        """Calculate importance score for consolidation"""
        importance = 0.5  # Base importance
        
        # Boost for confidence
        importance += insights.get('confidence', 0) * 0.3
        
        # Boost for multiple insights
        insight_count = len(insights.get('key_facts', [])) + len(insights.get('user_preferences', []))
        importance += min(0.2, insight_count * 0.05)
        
        # Boost for important topics
        important_topics = ['code', 'data', 'ai']
        if any(topic in insights.get('topics', []) for topic in important_topics):
            importance += 0.1
        
        return min(1.0, importance)
    
    def detect_memory_relationships(self, new_memory: Dict) -> List[Dict]:
        """Detect relationships between new memory and existing memories"""
        relationships = []
        
        try:
            # Search for similar memories
            similar_memories = self.memory_manager.vector_memory.search_hybrid(
                query_text=new_memory.get('content', ''),
                top_k=10
            )
            
            for similar_memory in similar_memories:
                if similar_memory.get('id') == new_memory.get('id'):
                    continue
                
                relationship = self._analyze_memory_relationship(new_memory, similar_memory)
                if relationship:
                    relationships.append(relationship)
                    self.relationships_detected += 1
            
        except Exception as e:
            logger.error(f"Relationship detection error: {e}")
        
        return relationships
    
    def _analyze_memory_relationship(self, memory1: Dict, memory2: Dict) -> Optional[Dict]:
        """Analyze relationship between two memories"""
        try:
            relationship_type = self._classify_relationship_type(memory1, memory2)
            if relationship_type == 'unrelated':
                return None
            
            confidence = self._calculate_relationship_confidence(memory1, memory2, relationship_type)
            if confidence < 0.3:
                return None
            
            return {
                'memory_1': memory1['id'],
                'memory_2': memory2['id'],
                'relationship_type': relationship_type,
                'confidence': confidence,
                'detected_at': time.time(),
                'metadata': {
                    'topic_overlap': self._calculate_topic_overlap(memory1, memory2),
                    'temporal_distance': abs(memory1.get('created_at', 0) - memory2.get('created_at', 0))
                }
            }
            
        except Exception as e:
            logger.error(f"Relationship analysis error: {e}")
            return None
    
    def _classify_relationship_type(self, memory1: Dict, memory2: Dict) -> str:
        """Classify the type of relationship between memories"""
        type1 = memory1.get('metadata', {}).get('consolidation_type', '')
        type2 = memory2.get('metadata', {}).get('consolidation_type', '')
        
        content1 = memory1.get('content', '').lower()
        content2 = memory2.get('content', '').lower()
        
        # Check for contradictions
        if self._are_contradictory(content1, content2):
            return 'contradiction'
        
        # Check for elaboration
        if self._is_elaboration(content1, content2):
            return 'elaboration'
        
        # Check for similarity
        if self._are_similar(content1, content2):
            return 'similar'
        
        # Check for causal relationship
        if self._is_causal(content1, content2):
            return 'causal'
        
        # Check for temporal sequence
        if self._is_temporal_sequence(memory1, memory2):
            return 'temporal'
        
        # Check for topical relationship
        if type1 == type2 and type1:
            return 'topical'
        
        return 'unrelated'
    
    def _are_contradictory(self, content1: str, content2: str) -> bool:
        """Check if two contents are contradictory"""
        contradiction_pairs = [
            (['is', 'true', 'correct', 'yes'], ['is not', 'false', 'incorrect', 'no']),
            (['should', 'must', 'need'], ['should not', 'must not', 'don\'t need']),
            (['always', 'never'], ['never', 'always']),
            (['increase', 'more'], ['decrease', 'less']),
            (['good', 'better'], ['bad', 'worse'])
        ]
        
        for positive, negative in contradiction_pairs:
            has_positive = any(word in content1 for word in positive)
            has_negative = any(word in content2 for word in negative)
            
            if has_positive and has_negative:
                # Check if they're talking about similar subjects
                words1 = set(content1.split())
                words2 = set(content2.split())
                overlap = len(words1.intersection(words2))
                
                if overlap >= 3:  # Significant word overlap
                    return True
        
        return False
    
    def _is_elaboration(self, content1: str, content2: str) -> bool:
        """Check if one content elaborates on another"""
        # If one is significantly longer and contains most words from the other
        words1 = set(content1.split())
        words2 = set(content2.split())
        
        if len(content1) > len(content2) * 1.5:
            overlap = len(words2.intersection(words1))
            return overlap / len(words2) > 0.7
        elif len(content2) > len(content1) * 1.5:
            overlap = len(words1.intersection(words2))
            return overlap / len(words1) > 0.7
        
        return False
    
    def _are_similar(self, content1: str, content2: str) -> bool:
        """Check if contents are similar"""
        words1 = set(content1.split())
        words2 = set(content2.split())
        
        if not words1 or not words2:
            return False
        
        overlap = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        jaccard_similarity = overlap / union if union > 0 else 0
        return jaccard_similarity > 0.4
    
    def _is_causal(self, content1: str, content2: str) -> bool:
        """Check if there's a causal relationship"""
        causal_indicators = [
            'because', 'since', 'therefore', 'thus', 'consequently',
            'as a result', 'leads to', 'causes', 'results in'
        ]
        
        combined = content1 + ' ' + content2
        return any(indicator in combined for indicator in causal_indicators)
    
    def _is_temporal_sequence(self, memory1: Dict, memory2: Dict) -> bool:
        """Check if memories form a temporal sequence"""
        time1 = memory1.get('created_at', 0)
        time2 = memory2.get('created_at', 0)
        
        # Close in time (within 1 hour) and similar topic
        time_diff = abs(time1 - time2)
        if time_diff < 3600:  # 1 hour
            topic1 = memory1.get('metadata', {}).get('consolidation_type', '')
            topic2 = memory2.get('metadata', {}).get('consolidation_type', '')
            return topic1 == topic2
        
        return False
    
    def _calculate_topic_overlap(self, memory1: Dict, memory2: Dict) -> float:
        """Calculate topic overlap between memories"""
        topics1 = memory1.get('metadata', {}).get('topics_covered', [])
        topics2 = memory2.get('metadata', {}).get('topics_covered', [])
        
        if not topics1 or not topics2:
            return 0.0
        
        overlap = len(set(topics1).intersection(set(topics2)))
        union = len(set(topics1).union(set(topics2)))
        
        return overlap / union if union > 0 else 0.0
    
    def _calculate_relationship_confidence(self, memory1: Dict, memory2: Dict, 
                                         relationship_type: str) -> float:
        """Calculate confidence in the detected relationship"""
        confidence = 0.5  # Base confidence
        
        # Boost based on relationship type certainty
        type_confidence = {
            'contradiction': 0.8,
            'elaboration': 0.7,
            'similar': 0.6,
            'causal': 0.6,
            'temporal': 0.5,
            'topical': 0.4
        }
        
        confidence = type_confidence.get(relationship_type, 0.3)
        
        # Adjust based on memory importance
        imp1 = memory1.get('importance', 0.5)
        imp2 = memory2.get('importance', 0.5)
        avg_importance = (imp1 + imp2) / 2
        confidence += (avg_importance - 0.5) * 0.2
        
        # Adjust based on recency
        time1 = memory1.get('created_at', 0)
        time2 = memory2.get('created_at', 0)
        current_time = time.time()
        
        avg_age = ((current_time - time1) + (current_time - time2)) / 2
        if avg_age < 86400:  # Less than 1 day old
            confidence += 0.1
        
        return min(1.0, max(0.0, confidence))
    
    def detect_memory_contradictions(self) -> List[Dict]:
        """Detect contradictions in memory"""
        contradictions = []
        
        try:
            # Get all memories for analysis
            all_memories = self.memory_manager.vector_memory.get_all_memories()
            
            # Group by topic for efficient comparison
            topic_groups = defaultdict(list)
            for memory in all_memories:
                topic = memory.get('metadata', {}).get('consolidation_type', 'general')
                topic_groups[topic].append(memory)
            
            # Check each topic group for contradictions
            for topic, memories in topic_groups.items():
                topic_contradictions = self._find_topic_contradictions(memories, topic)
                contradictions.extend(topic_contradictions)
            
        except Exception as e:
            logger.error(f"Contradiction detection error: {e}")
        
        return contradictions
    
    def _find_topic_contradictions(self, memories: List[Dict], topic: str) -> List[Dict]:
        """Find contradictions within a topic"""
        contradictions = []
        
        for i, memory1 in enumerate(memories):
            for j, memory2 in enumerate(memories[i+1:], i+1):
                content1 = memory1.get('content', '').lower()
                content2 = memory2.get('content', '').lower()
                
                if self._are_contradictory(content1, content2):
                    contradiction = {
                        'memory_1': memory1,
                        'memory_2': memory2,
                        'contradiction_type': 'factual',
                        'topic': topic,
                        'confidence': self._calculate_contradiction_confidence(memory1, memory2),
                        'detected_at': time.time()
                    }
                    
                    contradictions.append(contradiction)
        
        return contradictions
    
    def _calculate_contradiction_confidence(self, memory1: Dict, memory2: Dict) -> float:
        """Calculate confidence in contradiction detection"""
        # Base confidence for detected contradiction
        confidence = 0.7
        
        # Boost if both memories are important
        imp1 = memory1.get('importance', 0.5)
        imp2 = memory2.get('importance', 0.5)
        if imp1 > 0.7 and imp2 > 0.7:
            confidence += 0.2
        
        # Boost if memories are recent
        current_time = time.time()
        time1 = memory1.get('created_at', 0)
        time2 = memory2.get('created_at', 0)
        
        if current_time - time1 < 86400 or current_time - time2 < 86400:
            confidence += 0.1
        
        return min(1.0, confidence)
    
    def _update_memory_relationships(self, consolidation: Dict):
        """Update relationship tracking for new consolidation"""
        try:
            relationships = self.detect_memory_relationships(consolidation)
            
            for relationship in relationships:
                # Cache the relationship
                key = f"{relationship['memory_1']}_{relationship['memory_2']}"
                self.relationship_cache[key] = relationship
                
                # Add to consolidation metadata
                if 'relationships' not in consolidation['metadata']:
                    consolidation['metadata']['relationships'] = []
                
                consolidation['metadata']['relationships'].append({
                    'related_memory': relationship['memory_2'],
                    'relationship_type': relationship['relationship_type'],
                    'confidence': relationship['confidence']
                })
        
        except Exception as e:
            logger.error(f"Relationship update error: {e}")
    
    def get_consolidation_stats(self) -> Dict:
        """Get consolidation statistics"""
        return {
            'consolidations_created': self.consolidations_created,
            'relationships_detected': self.relationships_detected,
            'contradictions_resolved': self.contradictions_resolved,
            'recent_consolidations': len([
                c for c in self.consolidation_history
                if time.time() - c.get('created_at', 0) < 86400
            ]),
            'relationship_cache_size': len(self.relationship_cache)
        }
