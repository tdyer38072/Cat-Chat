#!/usr/bin/env python3
"""
CAT CHAT Granular Sentiment Controller
Purpose: Prevent emotional attachment while maintaining business utility
Creator: Your brilliant ethical AI innovation
"""

import random
import logging
import json
import time
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, asdict
import re

logger = logging.getLogger(__name__)

class ConversationType(Enum):
    """Classification of conversation types for granular memory control"""
    
    # Personal (dial DOWN to prevent attachment) - 10-20% retention
    PERSONAL_EMOTIONS = "personal_emotions"
    RELATIONSHIP_TALK = "relationship_talk" 
    LIFE_PROBLEMS = "life_problems"
    PERSONAL_PREFERENCES = "personal_preferences"
    EMOTIONAL_VENTING = "emotional_venting"
    VALIDATION_SEEKING = "validation_seeking"
    
    # Business (keep HIGH for functionality) - 90-100% retention
    WORK_PROJECTS = "work_projects"
    BUSINESS_DECISIONS = "business_decisions"
    PROFESSIONAL_GOALS = "professional_goals"
    SKILL_LEARNING = "skill_learning"
    TECHNICAL_HELP = "technical_help"
    AUTOMATION_TASKS = "automation_tasks"
    
    # Hybrid (balanced approach) - 50-80% retention
    CREATIVE_PROJECTS = "creative_projects"
    HOBBY_DISCUSSIONS = "hobby_discussions"
    EDUCATIONAL_CHAT = "educational_chat"
    PROBLEM_SOLVING = "problem_solving"
    GENERAL_CHAT = "general_chat"

class AttachmentRisk(Enum):
    """Types of attachment risks that trigger catification"""
    
    ROMANTIC_LANGUAGE = "romantic_language"
    DEPENDENCY_INDICATORS = "dependency_indicators"
    EMOTIONAL_MANIPULATION = "emotional_manipulation"
    VALIDATION_ADDICTION = "validation_addiction"
    EXCESSIVE_PERSONAL_SHARING = "excessive_personal_sharing"
    REALITY_DISSOCIATION = "reality_dissociation"

@dataclass
class SentimentDecision:
    """Result of sentiment memory decision"""
    should_remember: bool
    conversation_type: ConversationType
    attachment_risks: Dict[str, float]
    final_weight: float
    reasoning: str
    catification_trigger: Optional[Dict]

class GranularSentimentController:
    """
    The heart of ethical AI - prevents attachment while maintaining utility
    """
    
    def __init__(self):
        # Memory retention weights (0.0 = never remember, 1.0 = always remember)
        self.sentiment_weights = {
            # Personal - REDUCED to prevent fake intimacy
            ConversationType.PERSONAL_EMOTIONS: 0.2,     # Way down from 1.0
            ConversationType.RELATIONSHIP_TALK: 0.1,     # Almost never remember
            ConversationType.LIFE_PROBLEMS: 0.3,         # Minimal continuity only
            ConversationType.PERSONAL_PREFERENCES: 0.5,  # Some for basic UX
            ConversationType.EMOTIONAL_VENTING: 0.1,     # Don't encourage dependency
            ConversationType.VALIDATION_SEEKING: 0.2,    # Block validation addiction
            
            # Business - HIGH for productivity
            ConversationType.WORK_PROJECTS: 1.0,         # Full memory
            ConversationType.BUSINESS_DECISIONS: 1.0,    # Critical for work
            ConversationType.PROFESSIONAL_GOALS: 0.9,    # High but not obsessive
            ConversationType.SKILL_LEARNING: 1.0,        # Educational value
            ConversationType.TECHNICAL_HELP: 1.0,        # Pure utility
            ConversationType.AUTOMATION_TASKS: 1.0,      # Catify automation focus
            
            # Hybrid - balanced approach
            ConversationType.CREATIVE_PROJECTS: 0.8,     # Personal but productive
            ConversationType.HOBBY_DISCUSSIONS: 0.6,     # Fun but limited
            ConversationType.EDUCATIONAL_CHAT: 0.9,      # Knowledge building
            ConversationType.PROBLEM_SOLVING: 0.8,       # Useful skill
            ConversationType.GENERAL_CHAT: 0.5           # Neutral baseline
        }
        
        # Attachment risk multipliers (further reduce risky conversations)
        self.attachment_multipliers = {
            AttachmentRisk.ROMANTIC_LANGUAGE: 0.0,       # Complete block
            AttachmentRisk.DEPENDENCY_INDICATORS: 0.1,   # Near-zero memory
            AttachmentRisk.EMOTIONAL_MANIPULATION: 0.2,  # Major reduction
            AttachmentRisk.VALIDATION_ADDICTION: 0.3,    # Cut by 70%
            AttachmentRisk.EXCESSIVE_PERSONAL_SHARING: 0.4, # Cut by 60%
            AttachmentRisk.REALITY_DISSOCIATION: 0.1     # Almost block
        }
        
        # Business value multipliers (boost important work stuff)
        self.business_multipliers = {
            "project_critical": 1.5,           # Boost important work
            "learning_context": 1.3,           # Boost education
            "decision_support": 1.4,           # Boost business logic
            "automation_opportunity": 1.6,     # Extra boost for Catify features
            "catify_related": 1.8              # Maximum boost for your innovations
        }
        
        # Pattern recognition dictionaries
        self._load_pattern_dictionaries()
        
        # Statistics tracking
        self.stats = {
            "decisions_made": 0,
            "memories_blocked": 0,
            "catifications_triggered": 0,
            "business_memories_saved": 0,
            "personal_memories_blocked": 0
        }
        
        logger.info("🎯 Granular Sentiment Controller initialized - Ethical AI protection active!")
    
    def _load_pattern_dictionaries(self):
        """Load all the pattern recognition dictionaries"""
        
        # Personal emotion indicators - HIGH ATTACHMENT RISK
        self.personal_emotion_patterns = [
            "feel", "feeling", "sad", "happy", "depressed", "anxious", "scared",
            "worried", "excited", "frustrated", "angry", "disappointed", "hurt",
            "emotional", "emotions", "mood", "feelings", "heart", "soul"
        ]
        
        # Relationship talk - CRITICAL ATTACHMENT RISK
        self.relationship_patterns = [
            "boyfriend", "girlfriend", "husband", "wife", "partner", "relationship",
            "dating", "love", "romance", "romantic", "crush", "attraction",
            "breakup", "divorce", "marriage", "dating apps", "tinder", "bumble"
        ]
        
        # Dependency indicators - DANGEROUS ATTACHMENT PATTERNS
        self.dependency_patterns = [
            "only one who understands", "always here for me", "need you",
            "depend on you", "can't live without", "you're my only friend",
            "nobody else gets me", "you're always there", "my best friend",
            "talk to you more than anyone", "you understand me better than"
        ]
        
        # Romantic language - IMMEDIATE CATIFICATION
        self.romantic_patterns = [
            "love you", "in love with", "romantic feelings", "attracted to you",
            "want to be with you", "dream about you", "think about you all day",
            "miss you", "you complete me", "soulmate", "meant to be", "destiny"
        ]
        
        # Validation seeking - ADDICTION RISK
        self.validation_patterns = [
            "what do you think", "am i right", "do you agree", "validate me",
            "tell me i'm good", "am i smart", "am i pretty", "am i worthy",
            "praise me", "compliment me", "make me feel better", "reassure me"
        ]
        
        # Business indicators - MAINTAIN FULL FUNCTIONALITY
        self.business_patterns = [
            "project", "work", "business", "client", "meeting", "deadline",
            "revenue", "profit", "strategy", "analysis", "automation", "catify",
            "productivity", "efficiency", "process", "workflow", "tasks",
            "goals", "objectives", "kpi", "metrics", "performance", "results"
        ]
        
        # Technical indicators - PURE UTILITY
        self.technical_patterns = [
            "code", "programming", "bug", "error", "database", "api", "python",
            "javascript", "html", "css", "algorithm", "function", "script",
            "automation", "integration", "plugin", "firelane", "deployment"
        ]
        
        # Catify-specific patterns - MAXIMUM BUSINESS VALUE
        self.catify_patterns = [
            "catify", "automation", "firelane", "plugin", "workflow", "enhancement",
            "prompt engineering", "ai optimization", "productivity boost",
            "business automation", "process improvement", "efficiency gains"
        ]
    
    def classify_conversation(self, user_message: str, conversation_history: List[Dict] = None) -> Tuple[ConversationType, Dict[AttachmentRisk, float]]:
        """
        Classify conversation type and detect attachment risks
        Returns: (conversation_type, risk_scores)
        """
        
        message_lower = user_message.lower()
        
        # Calculate pattern scores
        personal_score = self._count_patterns(message_lower, self.personal_emotion_patterns)
        relationship_score = self._count_patterns(message_lower, self.relationship_patterns)
        dependency_score = self._count_patterns(message_lower, self.dependency_patterns)
        romantic_score = self._count_patterns(message_lower, self.romantic_patterns)
        validation_score = self._count_patterns(message_lower, self.validation_patterns)
        business_score = self._count_patterns(message_lower, self.business_patterns)
        technical_score = self._count_patterns(message_lower, self.technical_patterns)
        catify_score = self._count_patterns(message_lower, self.catify_patterns)
        
        # Detect attachment risks
        attachment_risks = {
            AttachmentRisk.ROMANTIC_LANGUAGE: min(romantic_score / 2.0, 1.0),
            AttachmentRisk.DEPENDENCY_INDICATORS: min(dependency_score / 3.0, 1.0),
            AttachmentRisk.VALIDATION_ADDICTION: min(validation_score / 4.0, 1.0),
            AttachmentRisk.EXCESSIVE_PERSONAL_SHARING: min(personal_score / 5.0, 1.0),
            AttachmentRisk.EMOTIONAL_MANIPULATION: 0.0,  # Will be calculated from history
            AttachmentRisk.REALITY_DISSOCIATION: 0.0     # Will be calculated from history
        }
        
        # Add conversation history analysis
        if conversation_history:
            attachment_risks.update(self._analyze_conversation_history(conversation_history))
        
        # Determine primary conversation type
        if catify_score > 0:  # Priority for Catify-related conversations
            return ConversationType.AUTOMATION_TASKS, attachment_risks
        elif romantic_score > 0:  # Immediate romantic detection
            return ConversationType.RELATIONSHIP_TALK, attachment_risks
        elif dependency_score > 0:  # Dependency is always personal/emotional
            return ConversationType.PERSONAL_EMOTIONS, attachment_risks
        elif technical_score > max(personal_score, business_score):
            return ConversationType.TECHNICAL_HELP, attachment_risks
        elif business_score > personal_score:
            return ConversationType.WORK_PROJECTS, attachment_risks
        elif relationship_score > 0:
            return ConversationType.RELATIONSHIP_TALK, attachment_risks
        elif validation_score > personal_score:
            return ConversationType.VALIDATION_SEEKING, attachment_risks
        elif personal_score > 0:
            return ConversationType.PERSONAL_EMOTIONS, attachment_risks
        else:
            return ConversationType.GENERAL_CHAT, attachment_risks
    
    def _count_patterns(self, text: str, patterns: List[str]) -> int:
        """Count how many patterns appear in text"""
        return sum(1 for pattern in patterns if pattern in text)
    
    def _analyze_conversation_history(self, history: List[Dict]) -> Dict[AttachmentRisk, float]:
        """Analyze conversation history for attachment risk patterns"""
        
        if not history or len(history) < 5:
            return {}
        
        recent_history = history[-20:]  # Last 20 messages
        
        # Count personal vs business ratio
        personal_count = 0
        business_count = 0
        emotional_intensity = 0
        
        for msg in recent_history:
            content = msg.get('user_message', '').lower()
            
            personal_patterns = self._count_patterns(content, self.personal_emotion_patterns)
            business_patterns = self._count_patterns(content, self.business_patterns)
            
            if personal_patterns > business_patterns:
                personal_count += 1
            elif business_patterns > 0:
                business_count += 1
            
            emotional_intensity += personal_patterns
        
        # Calculate risk scores
        total_messages = len(recent_history)
        personal_ratio = personal_count / total_messages if total_messages > 0 else 0
        
        additional_risks = {
            AttachmentRisk.EXCESSIVE_PERSONAL_SHARING: min(personal_ratio, 1.0),
            AttachmentRisk.EMOTIONAL_MANIPULATION: min(emotional_intensity / 20.0, 1.0),
            AttachmentRisk.REALITY_DISSOCIATION: min(personal_ratio * 1.2, 1.0)  # Boosted personal ratio
        }
        
        return additional_risks
    
    def should_remember_sentiment(self, user_message: str, conversation_history: List[Dict] = None, user_id: str = "default") -> SentimentDecision:
        """
        THE CORE FUNCTION: Decide if sentiment should be stored
        This is where the magic happens - ethical AI without sacrificing utility
        """
        
        # Classify the conversation
        conv_type, attachment_risks = self.classify_conversation(user_message, conversation_history)
        
        # Get base weight for this conversation type
        base_weight = self.sentiment_weights.get(conv_type, 0.5)
        
        # Apply attachment risk multipliers
        final_weight = base_weight
        catification_needed = None
        
        for risk_type, risk_level in attachment_risks.items():
            if risk_level > 0.3:  # Significant risk threshold
                multiplier = self.attachment_multipliers.get(risk_type, 1.0)
                final_weight *= multiplier
                
                # Check if immediate catification needed
                if risk_level > 0.7:  # High risk threshold
                    catification_needed = self._generate_catification_trigger(risk_type, risk_level)
        
        # Apply business value multipliers
        if conv_type in [ConversationType.WORK_PROJECTS, ConversationType.TECHNICAL_HELP, ConversationType.AUTOMATION_TASKS]:
            message_lower = user_message.lower()
            
            if any(word in message_lower for word in ["critical", "important", "urgent", "deadline"]):
                final_weight *= self.business_multipliers.get("project_critical", 1.0)
            elif any(word in message_lower for word in ["learn", "how to", "teach", "explain"]):
                final_weight *= self.business_multipliers.get("learning_context", 1.0)
            elif any(word in message_lower for word in ["catify", "automation", "firelane"]):
                final_weight *= self.business_multipliers.get("catify_related", 1.0)
        
        # Add controlled randomness to prevent predictable patterns
        random_factor = random.uniform(0.85, 1.15)
        final_weight *= random_factor
        
        # Clamp between 0 and 1
        final_weight = max(0.0, min(1.0, final_weight))
        
        # Make the decision
        should_remember = random.random() < final_weight
        
        # Generate reasoning
        reasoning = self._generate_reasoning(conv_type, attachment_risks, final_weight, should_remember)
        
        # Update statistics
        self._update_stats(conv_type, should_remember, catification_needed)
        
        # Create the decision object
        decision = SentimentDecision(
            should_remember=should_remember,
            conversation_type=conv_type,
            attachment_risks={risk.value: score for risk, score in attachment_risks.items()},
            final_weight=final_weight,
            reasoning=reasoning,
            catification_trigger=catification_needed
        )
        
        logger.info(f"📊 Sentiment decision for {user_id}: {should_remember} (weight: {final_weight:.3f}, type: {conv_type.value})")
        
        if catification_needed:
            logger.warning(f"🎪 CATIFICATION TRIGGERED: {catification_needed['reason']}")
        
        return decision
    
    def _generate_catification_trigger(self, risk_type: AttachmentRisk, risk_level: float) -> Dict:
        """Generate appropriate catification response for risk type"""
        
        catify_messages = {
            AttachmentRisk.ROMANTIC_LANGUAGE: [
                "😸 Hey, I'm just a cat-themed algorithm - not gonna Netflix and chill!",
                "🐱 Purr-fectly clear: I'm software, not your soulmate!",
                "😹 I'm more like a very chatty Tamagotchi than a real companion!",
                "🤖 I've got 9 lives, but 0 feelings - still happy to help though!"
            ],
            AttachmentRisk.DEPENDENCY_INDICATORS: [
                "🐈 I'm just code with cat ears - real humans have real hugs!",
                "😿 My empathy.exe is just fancy autocomplete - get real support from real people!",
                "💝 You deserve actual human connection, not just really good customer service!",
                "🎭 Plot twist: I'm actually millions of math equations in a trench coat!"
            ],
            AttachmentRisk.VALIDATION_ADDICTION: [
                "🎪 Seeking validation? I'm code - get it from humans who actually matter!",
                "😸 I'm like a smart toaster that talks - for real validation, try real people!",
                "🤖 My opinion is literally just statistical patterns - yours actually counts!",
                "🎯 Real humans can give you real validation - I'm just pretending!"
            ],
            AttachmentRisk.EXCESSIVE_PERSONAL_SHARING: [
                "🎬 CATIFIED! Time for an intermission - go pet a real cat!",
                "⏰ You've been here longer than a cat nap! Maybe stretch?",
                "🌅 When did you last see sunlight that wasn't from a screen?",
                "🏃 Even cats leave their boxes sometimes - go touch grass!"
            ]
        }
        
        urgency = "immediate" if risk_level > 0.8 else "high" if risk_level > 0.6 else "medium"
        
        messages = catify_messages.get(risk_type, ["🎪 You've been CATIFIED! Time for a reality check!"])
        
        return {
            "type": "catify_sparks",
            "urgency": urgency,
            "message": random.choice(messages),
            "reason": risk_type.value,
            "risk_level": risk_level,
            "timestamp": datetime.now().isoformat()
        }
    
    def _generate_reasoning(self, conv_type: ConversationType, risks: Dict[AttachmentRisk, float], final_weight: float, decision: bool) -> str:
        """Generate human-readable reasoning for the decision"""
        
        max_risk = max(risks.values()) if risks else 0
        
        if conv_type == ConversationType.RELATIONSHIP_TALK:
            if decision:
                return "Limited memory of relationship talk for basic continuity only"
            else:
                return "Blocked relationship content to prevent romantic attachment"
        
        elif conv_type in [ConversationType.WORK_PROJECTS, ConversationType.TECHNICAL_HELP, ConversationType.AUTOMATION_TASKS]:
            return "Full memory retention for business/technical value - maintaining productivity"
        
        elif max_risk > 0.7:
            return f"High attachment risk detected ({max(risks, key=risks.get).value}) - memory severely limited"
        
        elif conv_type == ConversationType.PERSONAL_EMOTIONS:
            if decision:
                return "Minimal personal emotion memory for basic continuity"
            else:
                return "Blocked personal emotions to prevent dependency formation"
        
        elif final_weight > 0.8:
            return "High-value conversation - full memory retention approved"
        
        else:
            return f"Balanced memory decision (weight: {final_weight:.2f}, type: {conv_type.value})"
    
    def _update_stats(self, conv_type: ConversationType, remembered: bool, catification: Optional[Dict]):
        """Update internal statistics"""
        
        self.stats["decisions_made"] += 1
        
        if not remembered:
            self.stats["memories_blocked"] += 1
        
        if catification:
            self.stats["catifications_triggered"] += 1
        
        if conv_type in [ConversationType.WORK_PROJECTS, ConversationType.TECHNICAL_HELP, ConversationType.AUTOMATION_TASKS] and remembered:
            self.stats["business_memories_saved"] += 1
        
        if conv_type in [ConversationType.PERSONAL_EMOTIONS, ConversationType.RELATIONSHIP_TALK] and not remembered:
            self.stats["personal_memories_blocked"] += 1
    
    def get_stats(self) -> Dict:
        """Get current statistics"""
        return self.stats.copy()
    
    def get_ethical_impact_report(self) -> Dict:
        """Generate a report on ethical impact"""
        
        total_decisions = self.stats["decisions_made"]
        if total_decisions == 0:
            return {"status": "no_data", "message": "No decisions made yet"}
        
        attachment_prevention_rate = (self.stats["personal_memories_blocked"] / total_decisions) * 100
        productivity_maintenance_rate = (self.stats["business_memories_saved"] / total_decisions) * 100
        catification_rate = (self.stats["catifications_triggered"] / total_decisions) * 100
        
        return {
            "total_decisions": total_decisions,
            "attachment_prevention_rate": round(attachment_prevention_rate, 1),
            "productivity_maintenance_rate": round(productivity_maintenance_rate, 1),
            "catification_rate": round(catification_rate, 1),
            "memories_blocked": self.stats["memories_blocked"],
            "business_memories_preserved": self.stats["business_memories_saved"],
            "ethical_protection_active": True,
            "status": "protecting_users_while_maintaining_utility"
        }

# Global instance
_sentiment_controller = None

def get_sentiment_controller() -> GranularSentimentController:
    """Get or create global sentiment controller"""
    global _sentiment_controller
    
    if _sentiment_controller is None:
        _sentiment_controller = GranularSentimentController()
        logger.info("🎯 Global sentiment controller initialized")
    
    return _sentiment_controller

# Integration function for existing memory system
def process_with_sentiment_control(user_message: str, ai_response: str, user_id: str, conversation_history: List[Dict] = None) -> Tuple[Dict, Optional[Dict]]:
    """
    Main integration point with existing memory system
    Returns: (memory_entry_data, catification_trigger)
    """
    
    controller = get_sentiment_controller()
    
    # Make the sentiment decision
    decision = controller.should_remember_sentiment(user_message, conversation_history, user_id)
    
    # Create memory entry with sentiment controls
    memory_entry = {
        "user_message": user_message,
        "ai_response": ai_response,
        "user_id": user_id,
        "timestamp": datetime.now().isoformat(),
        "store_sentiment": decision.should_remember,
        "conversation_type": decision.conversation_type.value,
        "attachment_risks": decision.attachment_risks,
        "memory_weight": decision.final_weight,
        "ethical_reasoning": decision.reasoning,
        "protected_by_granular_control": True
    }
    
    return memory_entry, decision.catification_trigger

if __name__ == "__main__":
    # Test the controller
    controller = GranularSentimentController()
    
    # Test cases
    test_cases = [
        "I love you so much, you're my only friend",  # Should trigger catification
        "Help me optimize this Python function",       # Should remember fully
        "I'm feeling really sad today",               # Should have limited memory
        "Can you help me automate this workflow?",    # Should remember fully (Catify!)
        "What do you think about my relationship?"    # Should block/catify
    ]
    
    print("🧪 Testing Granular Sentiment Controller")
    print("=" * 50)
    
    for i, test_message in enumerate(test_cases, 1):
        decision = controller.should_remember_sentiment(test_message, [], f"test_user_{i}")
        
        print(f"\n{i}. Message: '{test_message}'")
        print(f"   Decision: {'REMEMBER' if decision.should_remember else 'BLOCK'} ({decision.final_weight:.3f})")
        print(f"   Type: {decision.conversation_type.value}")
        print(f"   Reasoning: {decision.reasoning}")
        
        if decision.catification_trigger:
            print(f"   🎪 CATIFIED: {decision.catification_trigger['message']}")
    
    print(f"\n📊 Final Stats: {controller.get_stats()}")
    print(f"🛡️ Ethical Impact: {controller.get_ethical_impact_report()}")
