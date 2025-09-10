#!/usr/bin/env python3
"""
CAT CHAT Dynamic Semantic Learning System
Purpose: Learns user-specific vocabulary, professional domains, and personal patterns
"""

import logging
import json
import time
from typing import Dict, List, Set, Optional
from collections import defaultdict, Counter
import re
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class DynamicSemanticLearner:
    """Learns and adapts to user's specific vocabulary and domain expertise"""
    
    def __init__(self, user_tier='lite'):
        self.user_tier = user_tier
        
        # Dynamic vocabulary learning
        self.user_vocabulary = defaultdict(int)  # word -> frequency
        self.domain_clusters = defaultdict(lambda: defaultdict(int))  # domain -> {word: freq}
        self.personal_patterns = defaultdict(list)  # pattern_type -> [examples]
        
        # Tier-based limits for dynamic learning
        self.tier_limits = {
            'lite': {
                'max_dynamic_tags': 50,
                'max_personal_patterns': 100,
                'learning_depth': 'basic'
            },
            'pro': {
                'max_dynamic_tags': 200,
                'max_personal_patterns': 500,
                'learning_depth': 'intermediate'
            },
            'agency': {
                'max_dynamic_tags': 1000,
                'max_personal_patterns': 2000,
                'learning_depth': 'advanced'
            }
        }
        
        # Professional domain detection
        self.domain_vocabularies = {
            'legal': {
                'triggers': ['contract', 'litigation', 'statute', 'precedent', 'jurisdiction', 
                           'plaintiff', 'defendant', 'tort', 'liability', 'compliance'],
                'patterns': ['pursuant to', 'whereas', 'heretofore', 'notwithstanding'],
                'learned_terms': set()
            },
            'medical': {
                'triggers': ['diagnosis', 'treatment', 'patient', 'symptoms', 'prescription',
                           'pathology', 'clinical', 'therapeutic', 'prognosis', 'etiology'],
                'patterns': ['patient presents with', 'differential diagnosis', 'contraindicated'],
                'learned_terms': set()
            },
            'finance': {
                'triggers': ['portfolio', 'equity', 'liability', 'amortization', 'derivative',
                           'liquidity', 'valuation', 'arbitrage', 'volatility', 'hedge'],
                'patterns': ['basis points', 'year over year', 'net present value'],
                'learned_terms': set()
            },
            'engineering': {
                'triggers': ['specification', 'optimization', 'architecture', 'scalability',
                           'latency', 'throughput', 'redundancy', 'deployment', 'infrastructure'],
                'patterns': ['load balancing', 'fault tolerance', 'edge case'],
                'learned_terms': set()
            },
            'marketing': {
                'triggers': ['campaign', 'conversion', 'funnel', 'engagement', 'retention',
                           'attribution', 'segmentation', 'persona', 'acquisition', 'lifecycle'],
                'patterns': ['customer journey', 'brand awareness', 'market penetration'],
                'learned_terms': set()
            }
        }
        
        # Personal expression patterns
        self.expression_patterns = {
            'humor_style': defaultdict(int),  # sarcastic, witty, punny, etc.
            'communication_style': defaultdict(int),  # direct, verbose, casual, formal
            'interest_topics': defaultdict(int),  # what they care about
            'problem_solving_approach': defaultdict(int),  # systematic, creative, analytical
            'reference_types': defaultdict(int)  # pop culture, technical, historical
        }
        
        # Learning state
        self.learning_session = {
            'current_domain': None,
            'confidence_score': 0.0,
            'session_vocabulary': set(),
            'interaction_count': 0
        }
    
    def analyze_user_input(self, text: str, context: Dict = None) -> Dict:
        """Analyze user input for domain-specific learning"""
        
        analysis = {
            'detected_domain': None,
            'domain_confidence': 0.0,
            'new_terms_learned': [],
            'personal_patterns_detected': [],
            'vocabulary_expansion': {},
            'expression_style': {}
        }
        
        text_lower = text.lower()
        words = re.findall(r'\\b\\w+\\b', text_lower)
        
        # Detect professional domain
        domain_scores = {}
        for domain, vocab in self.domain_vocabularies.items():
            score = 0
            
            # Check known triggers
            for trigger in vocab['triggers']:
                if trigger in text_lower:
                    score += 2
            
            # Check learned domain-specific terms
            for learned_term in vocab['learned_terms']:
                if learned_term in text_lower:
                    score += 1.5
            
            # Check patterns
            for pattern in vocab['patterns']:
                if pattern in text_lower:
                    score += 3
            
            if score > 0:
                domain_scores[domain] = score
        
        # Determine primary domain
        if domain_scores:
            primary_domain = max(domain_scores.keys(), key=lambda x: domain_scores[x])
            analysis['detected_domain'] = primary_domain
            analysis['domain_confidence'] = min(1.0, domain_scores[primary_domain] / 10)
        
        # Learn new vocabulary dynamically
        if analysis['detected_domain']:
            new_terms = self._learn_domain_vocabulary(
                text, analysis['detected_domain'], words
            )
            analysis['new_terms_learned'] = new_terms
        
        # Detect personal expression patterns
        expression_analysis = self._analyze_expression_style(text, context)
        analysis['expression_style'] = expression_analysis
        
        # Update learning session
        self._update_learning_session(analysis)
        
        return analysis
    
    def _learn_domain_vocabulary(self, text: str, domain: str, words: List[str]) -> List[str]:
        """Learn new domain-specific vocabulary"""
        
        new_terms = []
        domain_vocab = self.domain_vocabularies[domain]
        
        # Check tier limits
        current_limit = self.tier_limits[self.user_tier]['max_dynamic_tags']
        current_count = len(domain_vocab['learned_terms'])
        
        if current_count >= current_limit:
            # Remove least frequent terms to make space
            term_frequencies = {term: self.domain_clusters[domain][term] 
                              for term in domain_vocab['learned_terms']}
            
            if term_frequencies:
                least_frequent = min(term_frequencies.keys(), 
                                   key=lambda x: term_frequencies[x])
                domain_vocab['learned_terms'].remove(least_frequent)
                del self.domain_clusters[domain][least_frequent]
        
        # Look for potential new domain terms
        for word in words:
            if len(word) > 3 and word not in domain_vocab['triggers']:
                # Check if word appears in domain context
                if self._is_likely_domain_term(word, domain, text):
                    if word not in domain_vocab['learned_terms']:
                        domain_vocab['learned_terms'].add(word)
                        new_terms.append(word)
                        logger.info(f\"Learned new {domain} term: {word}\")
                    
                    # Update frequency
                    self.domain_clusters[domain][word] += 1
        
        return new_terms
    
    def _is_likely_domain_term(self, word: str, domain: str, context: str) -> bool:
        \"\"\"Determine if a word is likely domain-specific\"\"\"\n        \n        # Simple heuristics for domain term detection\n        domain_heuristics = {\n            'legal': {\n                'suffixes': ['tion', 'ment', 'ance', 'ence'],\n                'prefixes': ['sub', 'pre', 'inter', 'contra'],\n                'context_words': ['court', 'law', 'legal', 'contract', 'agreement']\n            },\n            'medical': {\n                'suffixes': ['ology', 'itis', 'osis', 'emia', 'pathy'],\n                'prefixes': ['cardio', 'neuro', 'gastro', 'pulmo', 'hepato'],\n                'context_words': ['patient', 'medical', 'clinical', 'diagnosis']\n            },\n            'finance': {\n                'suffixes': ['tion', 'ity', 'ment', 'sis'],\n                'prefixes': ['macro', 'micro', 'multi', 'inter'],\n                'context_words': ['market', 'financial', 'investment', 'portfolio']\n            }\n        }\n        \n        if domain not in domain_heuristics:\n            return len(word) > 5  # Fallback: longer words more likely to be domain-specific\n        \n        heuristics = domain_heuristics[domain]\n        context_lower = context.lower()\n        \n        # Check if context contains domain words\n        context_relevance = any(ctx_word in context_lower \n                              for ctx_word in heuristics['context_words'])\n        \n        if not context_relevance:\n            return False\n        \n        # Check word structure\n        has_domain_suffix = any(word.endswith(suffix) for suffix in heuristics['suffixes'])\n        has_domain_prefix = any(word.startswith(prefix) for prefix in heuristics['prefixes'])\n        \n        return has_domain_suffix or has_domain_prefix or len(word) > 6\n    \n    def _analyze_expression_style(self, text: str, context: Dict = None) -> Dict:\n        \"\"\"Analyze user's personal expression patterns\"\"\"\n        \n        style_analysis = {\n            'humor_detected': [],\n            'communication_style': [],\n            'interest_signals': [],\n            'reference_types': []\n        }\n        \n        text_lower = text.lower()\n        \n        # Detect humor patterns\n        humor_indicators = {\n            'sarcastic': ['obviously', 'clearly', 'sure thing', 'yeah right'],\n            'punny': [' pun ', 'wordplay', ' play on '],\n            'witty': ['clever', 'smart', 'brilliant'],\n            'self_deprecating': ['i suck at', 'im terrible', 'i cant']\n        }\n        \n        for humor_type, indicators in humor_indicators.items():\n            for indicator in indicators:\n                if indicator in text_lower:\n                    style_analysis['humor_detected'].append(humor_type)\n                    self.expression_patterns['humor_style'][humor_type] += 1\n        \n        # Detect communication style\n        if len(text.split()) < 10:\n            style_analysis['communication_style'].append('concise')\n            self.expression_patterns['communication_style']['concise'] += 1\n        elif len(text.split()) > 50:\n            style_analysis['communication_style'].append('verbose')\n            self.expression_patterns['communication_style']['verbose'] += 1\n        \n        # Detect reference types\n        reference_patterns = {\n            'pop_culture': ['movie', 'show', 'netflix', 'disney', 'marvel', 'star wars'],\n            'technical': ['algorithm', 'framework', 'api', 'database', 'server'],\n            'historical': ['back in', 'used to', 'remember when', 'old days'],\n            'personal': ['my experience', 'when i', 'i remember', 'personally']\n        }\n        \n        for ref_type, patterns in reference_patterns.items():\n            for pattern in patterns:\n                if pattern in text_lower:\n                    style_analysis['reference_types'].append(ref_type)\n                    self.expression_patterns['reference_types'][ref_type] += 1\n        \n        return style_analysis\n    \n    def get_personalized_context(self, query: str, persona_id: str = None) -> Dict:\n        \"\"\"Get personalized context based on learned patterns\"\"\"\n        \n        context = {\n            'user_domain_expertise': [],\n            'communication_preferences': {},\n            'reference_style': [],\n            'suggested_memory_connections': [],\n            'persona_adaptations': {}\n        }\n        \n        # Identify user's domain expertise\n        for domain, vocab in self.domain_vocabularies.items():\n            if len(vocab['learned_terms']) > 5:  # Threshold for domain expertise\n                expertise_level = min(len(vocab['learned_terms']) / 20, 1.0)\n                context['user_domain_expertise'].append({\n                    'domain': domain,\n                    'expertise_level': expertise_level,\n                    'key_terms': list(vocab['learned_terms'])[:10]\n                })\n        \n        # Communication preferences\n        if self.expression_patterns['communication_style']:\n            most_common_style = max(\n                self.expression_patterns['communication_style'].keys(),\n                key=lambda x: self.expression_patterns['communication_style'][x]\n            )\n            context['communication_preferences']['primary_style'] = most_common_style\n        \n        # Reference style preferences\n        if self.expression_patterns['reference_types']:\n            preferred_references = sorted(\n                self.expression_patterns['reference_types'].items(),\n                key=lambda x: x[1], reverse=True\n            )[:3]\n            context['reference_style'] = [ref[0] for ref in preferred_references]\n        \n        # Persona-specific adaptations\n        if persona_id:\n            context['persona_adaptations'] = self._get_persona_adaptations(\n                persona_id, query\n            )\n        \n        return context\n    \n    def _get_persona_adaptations(self, persona_id: str, query: str) -> Dict:\n        \"\"\"Get persona-specific adaptations based on learned patterns\"\"\"\n        \n        adaptations = {\n            'memory_integration_style': 'subtle',\n            'reference_frequency': 'moderate',\n            'personal_connection_level': 'appropriate'\n        }\n        \n        # Persona-specific memory integration\n        persona_styles = {\n            'gen_z_vibes': {\n                'memory_integration_style': 'casual_references',\n                'reference_patterns': ['literally', 'no cap', 'fr fr'],\n                'connection_style': 'relatable_experiences'\n            },\n            'daemon_whisperer': {\n                'memory_integration_style': 'strategic_insights',\n                'reference_patterns': ['based on your pattern', 'strategic alignment'],\n                'connection_style': 'business_intelligence'\n            },\n            'creative': {\n                'memory_integration_style': 'inspirational_connections',\n                'reference_patterns': ['reminds me of', 'similar to when you'],\n                'connection_style': 'creative_parallels'\n            }\n        }\n        \n        if persona_id in persona_styles:\n            adaptations.update(persona_styles[persona_id])\n        \n        # Adapt based on user's learned preferences\n        humor_preference = max(\n            self.expression_patterns['humor_style'].items(),\n            key=lambda x: x[1], default=('none', 0)\n        )[0]\n        \n        if humor_preference != 'none':\n            adaptations['humor_integration'] = humor_preference\n        \n        return adaptations\n    \n    def generate_memory_connection(self, current_context: str, \n                                 persona_adaptations: Dict) -> Optional[str]:\n        \"\"\"Generate subtle memory connections based on learned patterns\"\"\"\n        \n        # Avoid being creepy - only connect when relevant and helpful\n        connection_triggers = {\n            'similar_problem': \"This reminds me of when you worked on\",\n            'expertise_reference': \"Given your experience with\",\n            'pattern_recognition': \"I notice you often approach this by\",\n            'preference_alignment': \"Since you prefer\"\n        }\n        \n        integration_style = persona_adaptations.get('memory_integration_style', 'subtle')\n        \n        if integration_style == 'casual_references':\n            return \"Yo, this is giving me vibes of that time you...\"\n        elif integration_style == 'strategic_insights':\n            return \"⚡ This aligns with your strategic pattern of...\"\n        elif integration_style == 'inspirational_connections':\n            return \"✨ This sparks a connection to your creative work on...\"\n        else:\n            return \"This builds on your previous experience with...\"\n    \n    def get_learning_analytics(self) -> Dict:\n        \"\"\"Get analytics about dynamic learning progress\"\"\"\n        \n        total_learned_terms = sum(\n            len(vocab['learned_terms']) \n            for vocab in self.domain_vocabularies.values()\n        )\n        \n        return {\n            'user_tier': self.user_tier,\n            'total_dynamic_terms': total_learned_terms,\n            'domain_expertise': {\n                domain: {\n                    'learned_terms_count': len(vocab['learned_terms']),\n                    'expertise_level': min(len(vocab['learned_terms']) / 20, 1.0),\n                    'top_terms': list(vocab['learned_terms'])[:5]\n                }\n                for domain, vocab in self.domain_vocabularies.items()\n                if vocab['learned_terms']\n            },\n            'expression_patterns': {\n                'humor_style': dict(self.expression_patterns['humor_style']),\n                'communication_style': dict(self.expression_patterns['communication_style']),\n                'reference_preferences': dict(self.expression_patterns['reference_types'])\n            },\n            'tier_limits': self.tier_limits[self.user_tier],\n            'learning_capacity_used': {\n                'dynamic_tags': f\"{total_learned_terms}/{self.tier_limits[self.user_tier]['max_dynamic_tags']}\",\n                'percentage': round(total_learned_terms / self.tier_limits[self.user_tier]['max_dynamic_tags'] * 100, 1)\n            }\n        }\n    \n    def cleanup_old_patterns(self, days_threshold: int = 30):\n        \"\"\"Clean up old, unused patterns to manage memory\"\"\"\n        \n        # Remove patterns that haven't been reinforced recently\n        cutoff_time = time.time() - (days_threshold * 24 * 3600)\n        \n        # This would be implemented with timestamp tracking\n        # For now, remove least frequent items if over limit\n        \n        for domain, vocab in self.domain_vocabularies.items():\n            if len(vocab['learned_terms']) > self.tier_limits[self.user_tier]['max_dynamic_tags'] * 0.8:\n                # Remove least frequent terms\n                term_frequencies = self.domain_clusters[domain]\n                sorted_terms = sorted(term_frequencies.items(), key=lambda x: x[1])\n                \n                terms_to_remove = sorted_terms[:len(sorted_terms)//4]  # Remove bottom 25%\n                \n                for term, _ in terms_to_remove:\n                    vocab['learned_terms'].discard(term)\n                    del self.domain_clusters[domain][term]\n                \n                logger.info(f\"Cleaned up {len(terms_to_remove)} old {domain} terms\")\n