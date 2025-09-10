#!/usr/bin/env python3
"""
CAT CHAT Advanced Memory Consolidation Engine
Purpose: AI-powered memory synthesis, relationship detection, and knowledge extraction
Version: 2.0 - Optional Advanced Features
"""

import json
import time
import logging
import re
from typing import Dict, List, Optional, Tuple, Set
from collections import defaultdict, Counter
from datetime import datetime, timedelta
import hashlib

logger = logging.getLogger(__name__)

class AdvancedMemoryConsolidator:
    """Advanced AI-powered memory consolidation with relationship mapping"""
    
    def __init__(self, memory_manager, vector_memory):
        self.memory_manager = memory_manager
        self.vector_memory = vector_memory
        
        # Advanced analytics
        self.knowledge_graph = defaultdict(set)
        self.topic_relationships = defaultdict(lambda: defaultdict(float))
        self.fact_database = {}
        self.contradiction_log = []
        
        # Performance tracking
        self.consolidations_created = 0
        self.relationships_detected = 0
        self.contradictions_resolved = 0
        
        # Initialize patterns
        self._init_consolidation_patterns()
    
    def _init_consolidation_patterns(self):
        """Initialize consolidation patterns for different types of content"""
        self.patterns = {
            'learning_sequence': {
                'triggers': ['how to', 'step by step', 'tutorial', 'guide'],
                'consolidation_type': 'procedural_knowledge',
                'importance_boost': 0.3
            },
            'problem_solving': {
                'triggers': ['error', 'fix', 'debug', 'troubleshoot', 'issue'],
                'consolidation_type': 'solution_knowledge',
                'importance_boost': 0.4
            },
            'factual_information': {
                'triggers': ['what is', 'definition', 'explain', 'about'],
                'consolidation_type': 'declarative_knowledge',
                'importance_boost': 0.2
            },
            'preferences': {
                'triggers': ['prefer', 'like', 'favorite', 'choose'],
                'consolidation_type': 'user_preferences',
                'importance_boost': 0.5
            },
            'creative_work': {
                'triggers': ['create', 'make', 'build', 'design', 'write'],
                'consolidation_type': 'creative_process',
                'importance_boost': 0.3
            }
        }
    
    def consolidate_session_advanced(self, session_entries: List[Dict], session_id: str) -> Dict:
        """Advanced session consolidation with AI-powered analysis"""
        try:
            if len(session_entries) < 2:
                return self._create_simple_consolidation(session_entries, session_id)
            
            # Extract conversation flow
            conversation_flow = self._extract_conversation_flow(session_entries)
            
            # Detect knowledge patterns
            knowledge_patterns = self._detect_knowledge_patterns(session_entries)
            
            # Extract key facts and relationships
            facts = self._extract_session_facts(session_entries)
            relationships = self._detect_session_relationships(session_entries)
            
            # Generate comprehensive summary
            summary = self._generate_intelligent_summary(
                conversation_flow, knowledge_patterns, facts, relationships
            )
            
            # Create consolidation record
            consolidation = {
                'session_id': session_id,
                'timestamp': time.time(),
                'type': 'advanced_consolidation',
                'summary': summary,
                'conversation_flow': conversation_flow,
                'knowledge_patterns': knowledge_patterns,
                'extracted_facts': facts,
                'relationships': relationships,
                'importance_score': self._calculate_session_importance(session_entries),
                'entries_count': len(session_entries)
            }
            
            # Store in vector memory
            if self.vector_memory:
                vector_id = self.vector_memory.add_vector(
                    text=summary['main_summary'],
                    metadata={
                        'type': 'session_consolidation',
                        'session_id': session_id,
                        'knowledge_patterns': knowledge_patterns,
                        'importance': consolidation['importance_score']
                    },
                    category='consolidation',
                    importance=consolidation['importance_score']
                )
                consolidation['vector_id'] = vector_id
            
            # Update knowledge graph
            self._update_knowledge_graph(facts, relationships)
            
            # Track performance
            self.consolidations_created += 1
            self.relationships_detected += len(relationships)
            
            logger.info(f"Advanced consolidation created for session {session_id}: {len(facts)} facts, {len(relationships)} relationships")
            
            return consolidation
            
        except Exception as e:
            logger.error(f"Advanced consolidation error: {e}")
            return self._create_simple_consolidation(session_entries, session_id)
    
    def _extract_conversation_flow(self, entries: List[Dict]) -> Dict:
        """Extract the logical flow of conversation"""
        flow = {
            'topics_discussed': [],
            'topic_transitions': [],
            'question_answer_pairs': [],
            'problem_resolution_attempts': [],
            'learning_progression': []
        }
        
        current_topic = None
        
        for i, entry in enumerate(entries):
            if entry.get('type') == 'user_input':
                text = entry.get('text', '')
                topic = self.memory_manager._extract_topic(text)
                
                # Track topic transitions
                if current_topic and topic != current_topic:
                    flow['topic_transitions'].append({
                        'from_topic': current_topic,
                        'to_topic': topic,
                        'transition_point': i
                    })
                
                current_topic = topic
                if topic not in flow['topics_discussed']:
                    flow['topics_discussed'].append(topic)
                
                # Detect question-answer patterns
                if any(q in text.lower() for q in ['?', 'how', 'what', 'why', 'when']):
                    # Look for response in next entries
                    response = self._find_response_to_question(entries, i)
                    if response:
                        flow['question_answer_pairs'].append({
                            'question': text,
                            'answer': response,
                            'question_index': i
                        })
                
                # Detect problem-solving sequences
                if any(p in text.lower() for p in ['error', 'problem', 'issue', 'fix']):
                    resolution = self._find_problem_resolution(entries, i)
                    if resolution:
                        flow['problem_resolution_attempts'].append({
                            'problem': text,
                            'resolution': resolution,
                            'problem_index': i
                        })
        
        return flow
    
    def _detect_knowledge_patterns(self, entries: List[Dict]) -> List[Dict]:
        """Detect specific knowledge patterns in the session"""
        patterns_found = []
        
        for pattern_name, pattern_config in self.patterns.items():
            triggers = pattern_config['triggers']
            
            # Count pattern matches
            matches = []
            for entry in entries:
                text = entry.get('text', '').lower()
                if any(trigger in text for trigger in triggers):
                    matches.append({
                        'entry': entry,
                        'pattern': pattern_name,
                        'confidence': self._calculate_pattern_confidence(text, triggers)
                    })
            
            if matches:
                patterns_found.append({
                    'pattern_name': pattern_name,
                    'pattern_type': pattern_config['consolidation_type'],
                    'matches': matches,
                    'strength': len(matches) / len(entries),
                    'importance_boost': pattern_config['importance_boost']
                })
        
        return patterns_found
    
    def _extract_session_facts(self, entries: List[Dict]) -> List[Dict]:
        """Extract factual information from session"""
        facts = []
        
        for entry in entries:
            text = entry.get('text', '')
            
            # Extract definitive statements
            definitive_patterns = [
                r'(.+) is (.+)',
                r'(.+) can (.+)',
                r'(.+) should (.+)',
                r'(.+) means (.+)',
                r'(.+) causes (.+)'
            ]
            
            for pattern in definitive_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if len(match) == 2:
                        subject, predicate = match
                        fact = {
                            'subject': subject.strip(),
                            'predicate': predicate.strip(),
                            'source_text': text,
                            'timestamp': entry.get('timestamp', time.time()),
                            'confidence': self._calculate_fact_confidence(text),
                            'fact_id': self._generate_fact_id(subject, predicate)
                        }
                        facts.append(fact)
        
        # Deduplicate and rank facts
        unique_facts = self._deduplicate_facts(facts)
        return sorted(unique_facts, key=lambda x: x['confidence'], reverse=True)
    
    def _detect_session_relationships(self, entries: List[Dict]) -> List[Dict]:
        """Detect relationships between concepts in the session"""
        relationships = []
        
        # Extract entities (nouns) from all entries
        entities = set()
        for entry in entries:
            text = entry.get('text', '')
            # Simple entity extraction (in production, use NLP library)
            words = re.findall(r'\b[A-Z][a-z]+\b', text)
            entities.update(words)
        
        # Detect relationships between entities
        for entry in entries:
            text = entry.get('text', '').lower()
            
            # Relationship patterns
            relationship_patterns = [
                (r'(.+) is related to (.+)', 'related_to'),
                (r'(.+) depends on (.+)', 'depends_on'),
                (r'(.+) is part of (.+)', 'part_of'),
                (r'(.+) leads to (.+)', 'leads_to'),
                (r'(.+) is similar to (.+)', 'similar_to'),
                (r'(.+) is different from (.+)', 'different_from')
            ]
            
            for pattern, relation_type in relationship_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if len(match) == 2:
                        entity1, entity2 = match
                        relationship = {
                            'entity1': entity1.strip(),
                            'relation_type': relation_type,
                            'entity2': entity2.strip(),
                            'source_text': text,
                            'confidence': self._calculate_relationship_confidence(text),
                            'timestamp': entry.get('timestamp', time.time())
                        }
                        relationships.append(relationship)
        
        return relationships
    
    def _generate_intelligent_summary(self, flow: Dict, patterns: List[Dict], 
                                    facts: List[Dict], relationships: List[Dict]) -> Dict:
        """Generate an intelligent summary of the session"""
        
        # Main summary
        main_points = []
        
        if flow['topics_discussed']:
            topics_str = ', '.join(flow['topics_discussed'])
            main_points.append(f"Discussed topics: {topics_str}")
        
        if flow['question_answer_pairs']:
            main_points.append(f"Resolved {len(flow['question_answer_pairs'])} questions")
        
        if flow['problem_resolution_attempts']:
            main_points.append(f"Worked on {len(flow['problem_resolution_attempts'])} problems")
        
        # Pattern summary
        pattern_summary = []
        for pattern in patterns:
            pattern_summary.append(f"{pattern['pattern_name']} (strength: {pattern['strength']:.2f})")
        
        # Key insights
        insights = []
        if len(facts) > 3:
            insights.append(f"Extracted {len(facts)} key facts")
        if len(relationships) > 2:
            insights.append(f"Identified {len(relationships)} concept relationships")
        if len(flow['topic_transitions']) > 1:
            insights.append("Multi-topic conversation with logical flow")
        
        return {
            'main_summary': '. '.join(main_points),
            'pattern_summary': pattern_summary,
            'key_insights': insights,
            'learning_outcome': self._determine_learning_outcome(patterns, facts),
            'session_type': self._classify_session_type(flow, patterns)
        }
    
    def _calculate_session_importance(self, entries: List[Dict]) -> float:
        """Calculate overall importance score for the session"""
        base_score = 0.5
        
        # Length factor
        length_factor = min(len(entries) / 10, 1.0) * 0.2
        
        # Feedback factor
        feedback_entries = [e for e in entries if e.get('type') == 'feedback']
        positive_feedback = sum(1 for e in feedback_entries if e.get('feedback') == 'yes')
        if feedback_entries:
            feedback_factor = (positive_feedback / len(feedback_entries)) * 0.3
        else:
            feedback_factor = 0
        
        # Pattern factor
        pattern_factor = 0
        for entry in entries:
            text = entry.get('text', '').lower()
            for pattern_config in self.patterns.values():
                if any(trigger in text for trigger in pattern_config['triggers']):
                    pattern_factor += pattern_config['importance_boost'] / len(entries)
        
        return min(base_score + length_factor + feedback_factor + pattern_factor, 1.0)
    
    def detect_memory_contradictions(self) -> List[Dict]:
        """Detect contradictions in the knowledge base"""
        contradictions = []
        
        # Check facts for contradictions
        fact_groups = defaultdict(list)
        
        # Group facts by subject
        for fact_id, fact in self.fact_database.items():
            subject = fact['subject'].lower()
            fact_groups[subject].append(fact)
        
        # Check for contradictory statements about the same subject
        for subject, facts in fact_groups.items():
            if len(facts) > 1:
                for i, fact1 in enumerate(facts):
                    for fact2 in facts[i+1:]:
                        contradiction_score = self._calculate_contradiction_score(fact1, fact2)
                        if contradiction_score > 0.7:
                            contradictions.append({
                                'type': 'factual_contradiction',
                                'fact1': fact1,
                                'fact2': fact2,
                                'subject': subject,
                                'contradiction_score': contradiction_score,
                                'detected_at': time.time()
                            })
        
        return contradictions
    
    def resolve_contradiction(self, contradiction: Dict) -> Dict:
        """Attempt to resolve a detected contradiction"""
        try:
            fact1 = contradiction['fact1']
            fact2 = contradiction['fact2']
            
            # Simple resolution strategy: keep fact with higher confidence
            if fact1['confidence'] > fact2['confidence']:
                winner = fact1
                loser = fact2
            else:
                winner = fact2
                loser = fact1
            
            resolution = {
                'contradiction_id': contradiction.get('contradiction_id'),
                'resolution_method': 'confidence_based',
                'winning_fact': winner,
                'deprecated_fact': loser,
                'resolution_confidence': abs(winner['confidence'] - loser['confidence']),
                'resolved_at': time.time()
            }
            
            # Remove the losing fact from database
            if loser.get('fact_id') in self.fact_database:
                del self.fact_database[loser['fact_id']]
            
            # Log the resolution
            self.contradiction_log.append(resolution)
            self.contradictions_resolved += 1
            
            return resolution
            
        except Exception as e:
            logger.error(f"Contradiction resolution error: {e}")
            return {}
    
    def get_consolidation_stats(self) -> Dict:
        """Get comprehensive consolidation statistics"""
        return {
            'total_consolidations': self.consolidations_created,
            'relationships_detected': self.relationships_detected,
            'contradictions_resolved': self.contradictions_resolved,
            'knowledge_graph_size': len(self.knowledge_graph),
            'fact_database_size': len(self.fact_database),
            'topic_relationships': len(self.topic_relationships)
        }
    
    def get_knowledge_insights(self) -> Dict:
        """Get insights from the knowledge graph"""
        insights = {
            'most_connected_topics': [],
            'strongest_relationships': [],
            'knowledge_clusters': [],
            'learning_patterns': []
        }
        
        # Find most connected topics
        topic_connections = {topic: len(connections) 
                           for topic, connections in self.knowledge_graph.items()}
        insights['most_connected_topics'] = sorted(
            topic_connections.items(), key=lambda x: x[1], reverse=True
        )[:5]
        
        # Find strongest topic relationships
        all_relationships = []
        for topic1, relationships in self.topic_relationships.items():
            for topic2, strength in relationships.items():
                all_relationships.append((topic1, topic2, strength))
        
        insights['strongest_relationships'] = sorted(
            all_relationships, key=lambda x: x[2], reverse=True
        )[:10]
        
        return insights
    
    # Helper methods
    def _create_simple_consolidation(self, entries: List[Dict], session_id: str) -> Dict:
        """Create a simple consolidation for short sessions"""
        return {
            'session_id': session_id,
            'type': 'simple_consolidation',
            'summary': f"Brief session with {len(entries)} interactions",
            'timestamp': time.time()
        }
    
    def _find_response_to_question(self, entries: List[Dict], question_index: int) -> Optional[str]:
        """Find the response to a question in subsequent entries"""
        # Look for assistant responses in the next few entries
        for i in range(question_index + 1, min(question_index + 3, len(entries))):
            entry = entries[i]
            if entry.get('type') == 'assistant_response':
                return entry.get('text', '')
        return None
    
    def _find_problem_resolution(self, entries: List[Dict], problem_index: int) -> Optional[str]:
        """Find resolution attempts for a problem"""
        resolutions = []
        for i in range(problem_index + 1, len(entries)):
            entry = entries[i]
            text = entry.get('text', '').lower()
            if any(r in text for r in ['solved', 'fixed', 'works', 'resolved']):
                resolutions.append(entry.get('text', ''))
        return '. '.join(resolutions) if resolutions else None
    
    def _calculate_pattern_confidence(self, text: str, triggers: List[str]) -> float:
        """Calculate confidence score for pattern matching"""
        matches = sum(1 for trigger in triggers if trigger in text)
        return min(matches / len(triggers), 1.0)
    
    def _calculate_fact_confidence(self, text: str) -> float:
        """Calculate confidence score for extracted facts"""
        # Simple heuristic based on text characteristics
        confidence = 0.5
        
        if any(indicator in text.lower() for indicator in ['definitely', 'always', 'never']):
            confidence += 0.3
        elif any(indicator in text.lower() for indicator in ['probably', 'might', 'could']):
            confidence -= 0.2
        
        if len(text) > 50:  # Longer texts might be more reliable
            confidence += 0.1
        
        return max(0.1, min(confidence, 0.9))
    
    def _calculate_relationship_confidence(self, text: str) -> float:
        """Calculate confidence for relationship extraction"""
        return self._calculate_fact_confidence(text)
    
    def _deduplicate_facts(self, facts: List[Dict]) -> List[Dict]:
        """Remove duplicate facts"""
        seen_facts = set()
        unique_facts = []
        
        for fact in facts:
            fact_signature = f"{fact['subject'].lower()}:{fact['predicate'].lower()}"
            if fact_signature not in seen_facts:
                seen_facts.add(fact_signature)
                unique_facts.append(fact)
        
        return unique_facts
    
    def _generate_fact_id(self, subject: str, predicate: str) -> str:
        """Generate unique ID for a fact"""
        content = f"{subject}:{predicate}:{time.time()}"
        return hashlib.md5(content.encode()).hexdigest()[:12]
    
    def _determine_learning_outcome(self, patterns: List[Dict], facts: List[Dict]) -> str:
        """Determine what was learned in the session"""
        if not patterns and not facts:
            return "exploratory_conversation"
        
        pattern_types = [p['pattern_type'] for p in patterns]
        
        if 'procedural_knowledge' in pattern_types:
            return "learned_process"
        elif 'solution_knowledge' in pattern_types:
            return "problem_solved"
        elif 'declarative_knowledge' in pattern_types:
            return "gained_understanding"
        elif 'user_preferences' in pattern_types:
            return "preference_clarification"
        else:
            return "general_knowledge_exchange"
    
    def _classify_session_type(self, flow: Dict, patterns: List[Dict]) -> str:
        """Classify the type of session"""
        if len(flow['problem_resolution_attempts']) > 0:
            return "troubleshooting_session"
        elif len(flow['question_answer_pairs']) > 2:
            return "learning_session"
        elif len(flow['topic_transitions']) > 2:
            return "exploratory_session"
        else:
            return "focused_session"
    
    def _calculate_contradiction_score(self, fact1: Dict, fact2: Dict) -> float:
        """Calculate how contradictory two facts are"""
        # Simple contradiction detection
        pred1 = fact1['predicate'].lower()
        pred2 = fact2['predicate'].lower()
        
        # Look for opposite statements
        opposites = [
            ('is', 'is not'), ('can', 'cannot'), ('should', 'should not'),
            ('true', 'false'), ('correct', 'incorrect'), ('good', 'bad')
        ]
        
        for pos, neg in opposites:
            if (pos in pred1 and neg in pred2) or (neg in pred1 and pos in pred2):
                return 0.9
        
        # Look for conflicting numbers or values
        if re.search(r'\d+', pred1) and re.search(r'\d+', pred2):
            nums1 = re.findall(r'\d+', pred1)
            nums2 = re.findall(r'\d+', pred2)
            if nums1 != nums2:
                return 0.7
        
        return 0.0
    
    def _update_knowledge_graph(self, facts: List[Dict], relationships: List[Dict]):
        """Update the knowledge graph with new facts and relationships"""
        # Add facts to database
        for fact in facts:
            self.fact_database[fact['fact_id']] = fact
        
        # Add relationships to graph
        for rel in relationships:
            entity1 = rel['entity1'].lower()
            entity2 = rel['entity2'].lower()
            self.knowledge_graph[entity1].add(entity2)
            self.knowledge_graph[entity2].add(entity1)
            
            # Update relationship strength
            self.topic_relationships[entity1][entity2] += 0.1
            self.topic_relationships[entity2][entity1] += 0.1
