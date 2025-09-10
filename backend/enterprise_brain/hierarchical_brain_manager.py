#!/usr/bin/env python3
"""
CAT CHAT Hierarchical Brain Manager
Purpose: Multi-tier enterprise knowledge management with role-based access
Integration: Seamlessly extends existing enhanced_memory_manager.py
"""

import json
import time
import logging
import threading
import hashlib
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path
from enum import IntEnum
from dataclasses import dataclass, asdict
from collections import defaultdict

# Import strict memory isolation enforcer
from memory_isolation_enforcer import MemoryIsolationEnforcer

logger = logging.getLogger(__name__)

# === KNOWLEDGE TIER DEFINITIONS ===
# 🔮 FUTURE ENHANCEMENT: Add board-level tier (6) for public companies
# 🔮 FUTURE ENHANCEMENT: Add consultant/contractor tier (0) with time-limited access
# 🔮 FUTURE ENHANCEMENT: Support custom role hierarchies per company

class KnowledgeTier(IntEnum):
    """Corporate knowledge access levels"""
    EMPLOYEE = 1      # General staff, contractors
    TEAM_LEAD = 2     # Team leaders, senior staff
    MIDDLE_MGMT = 3   # Department managers, directors
    SENIOR_MGMT = 4   # VPs, senior directors
    EXECUTIVE = 5     # C-Suite, executive team

@dataclass
class UserRole:
    """User role definition with enterprise context"""
    user_id: str
    email: str
    tier: KnowledgeTier
    department: str
    title: str
    reports_to: Optional[str] = None
    direct_reports: List[str] = None
    access_groups: List[str] = None
    
    # 🔮 FUTURE ENHANCEMENT: Add project-based access controls
    # 🔮 FUTURE ENHANCEMENT: Add time-limited role escalation
    # 🔮 FUTURE ENHANCEMENT: Add location-based access restrictions
    
    def __post_init__(self):
        if self.direct_reports is None:
            self.direct_reports = []
        if self.access_groups is None:
            self.access_groups = []

@dataclass 
class KnowledgeEntry:
    """Enhanced knowledge entry with tier-based access"""
    id: str
    content: str
    author_id: str
    author_tier: KnowledgeTier
    created_at: float
    tier_classification: KnowledgeTier
    department: str
    tags: List[str]
    sensitivity_score: float = 0.5
    access_log: List[Dict] = None
    
    # 🔮 FUTURE ENHANCEMENT: Add automatic content classification using ML
    # 🔮 FUTURE ENHANCEMENT: Add knowledge aging/decay modeling
    # 🔮 FUTURE ENHANCEMENT: Add collaborative editing history
    
    def __post_init__(self):
        if self.access_log is None:
            self.access_log = []

class HierarchicalBrainManager:
    """
    Enterprise Brain Manager - Integrates with existing CAT CHAT memory system
    
    🔮 FUTURE ENHANCEMENT: Add department-specific knowledge silos
    🔮 FUTURE ENHANCEMENT: Implement knowledge expiration based on role changes
    🔮 FUTURE ENHANCEMENT: Add cross-company knowledge sharing (with permission)
    🔮 FUTURE ENHANCEMENT: Add AI-powered knowledge synthesis across tiers
    """
    
    def __init__(self, company_id: str, memory_manager=None):
        self.company_id = company_id
        self.memory_manager = memory_manager  # Existing enhanced memory manager
        
        # Role and access management
        self.user_roles: Dict[str, UserRole] = {}
        self.knowledge_entries: Dict[str, KnowledgeEntry] = {}
        
        # Knowledge flow tracking
        self.knowledge_flows: List[Dict] = []
        self.retention_analytics: Dict = {}
        
        # Thread safety
        self.lock = threading.RLock()
        
        # 🔒 STRICT MEMORY ISOLATION ENFORCER
        self._isolation_enforcer = MemoryIsolationEnforcer()
        self._access_audit_log: List[Dict] = []
        
        # Validate tier boundaries on startup
        validation = self._isolation_enforcer.validate_tier_boundaries()
        if not validation['valid']:
            logger.error(f"❌ SECURITY RISK: Tier boundary validation failed: {validation['issues']}")
            raise ValueError("Memory isolation configuration is invalid - security risk detected")
        
        # Load existing data
        self._load_enterprise_data()
        
        logger.info(f"🔒 Hierarchical Brain Manager initialized with STRICT memory isolation for company: {company_id}")
        logger.info(f"🛡️ Memory isolation policy: STRICT tier separation - lower tiers CANNOT access higher tier memories")
    
    def _load_enterprise_data(self):
        """Load enterprise-specific data"""
        try:
            enterprise_file = Path(f"data/enterprise_{self.company_id}.json")
            if enterprise_file.exists():
                with open(enterprise_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                # Load user roles
                for role_data in data.get('user_roles', []):
                    role = UserRole(**role_data)
                    self.user_roles[role.user_id] = role
                
                # Load knowledge entries
                for entry_data in data.get('knowledge_entries', []):
                    entry = KnowledgeEntry(**entry_data)
                    self.knowledge_entries[entry.id] = entry
                    
                logger.info(f"Loaded {len(self.user_roles)} users and {len(self.knowledge_entries)} knowledge entries")
        except Exception as e:
            logger.error(f"Failed to load enterprise data: {e}")
    
    def _save_enterprise_data(self):
        """Save enterprise data to disk"""
        try:
            enterprise_file = Path(f"data/enterprise_{self.company_id}.json")
            enterprise_file.parent.mkdir(exist_ok=True)
            
            data = {
                'company_id': self.company_id,
                'user_roles': [asdict(role) for role in self.user_roles.values()],
                'knowledge_entries': [asdict(entry) for entry in self.knowledge_entries.values()],
                'knowledge_flows': self.knowledge_flows,
                'last_updated': time.time()
            }
            
            with open(enterprise_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            logger.error(f"Failed to save enterprise data: {e}")
    
    # === USER ROLE MANAGEMENT ===
    
    def add_user_role(self, user_role: UserRole) -> bool:
        """
        Add or update user role in enterprise hierarchy
        
        🔮 FUTURE ENHANCEMENT: Add automatic role validation against org chart
        🔮 FUTURE ENHANCEMENT: Add role change notifications to affected users
        🔮 FUTURE ENHANCEMENT: Add approval workflow for role changes
        """
        try:
            with self.lock:
                self.user_roles[user_role.user_id] = user_role
                self._save_enterprise_data()
                
                # 🔮 FUTURE: Add role change audit log
                # 🔮 FUTURE: Trigger knowledge access recalculation
                
                logger.info(f"Added/updated role for {user_role.email} with tier {user_role.tier.name}")
                return True
        except Exception as e:
            logger.error(f"Failed to add user role: {e}")
            return False
    
    def get_user_role(self, user_id: str) -> Optional[UserRole]:
        """Get user role information"""
        return self.user_roles.get(user_id)
    
    def get_user_tier(self, user_id: str) -> KnowledgeTier:
        """Get user's knowledge tier"""
        role = self.get_user_role(user_id)
        return role.tier if role else KnowledgeTier.EMPLOYEE
    
    # === KNOWLEDGE MANAGEMENT ===
    
    def add_knowledge(self, content: str, author_id: str, department: str = "general", 
                     tags: List[str] = None, auto_classify: bool = True) -> str:
        """
        Add knowledge to hierarchical brain system
        
        🔮 FUTURE ENHANCEMENT: Add automatic sensitivity classification using ML
        🔮 FUTURE ENHANCEMENT: Add duplicate detection and knowledge merging
        🔮 FUTURE ENHANCEMENT: Add knowledge quality scoring based on usage
        """
        try:
            with self.lock:
                # Get author info
                author_role = self.get_user_role(author_id)
                if not author_role:
                    logger.warning(f"Unknown author: {author_id}")
                    return None
                
                # Create knowledge entry
                entry_id = self._generate_knowledge_id(content, author_id)
                
                # Auto-classify tier based on content and author
                if auto_classify:
                    tier_classification = self._classify_knowledge_tier(content, author_role)
                else:
                    tier_classification = author_role.tier
                
                entry = KnowledgeEntry(
                    id=entry_id,
                    content=content,
                    author_id=author_id,
                    author_tier=author_role.tier,
                    created_at=time.time(),
                    tier_classification=tier_classification,
                    department=department,
                    tags=tags or [],
                    sensitivity_score=self._calculate_sensitivity_score(content)
                )
                
                self.knowledge_entries[entry_id] = entry
                
                # Also add to existing memory system for backwards compatibility
                if self.memory_manager:
                    self.memory_manager.add_conversation_turn(
                        user_message=f"Knowledge entry from {author_role.email}",
                        ai_response=content,
                        user_id=author_id,
                        metadata={
                            'type': 'enterprise_knowledge',
                            'tier': tier_classification.name,
                            'department': department,
                            'tags': tags or []
                        }
                    )
                
                self._save_enterprise_data()
                
                # 🔮 FUTURE: Add knowledge graph relationships
                # 🔮 FUTURE: Trigger automatic knowledge distribution
                
                logger.info(f"Added knowledge entry {entry_id} with tier {tier_classification.name}")
                return entry_id
                
        except Exception as e:
            logger.error(f"Failed to add knowledge: {e}")
            return None
    
    def search_knowledge(self, query: str, requesting_user_id: str, 
                        limit: int = 20, department: str = None) -> List[Dict]:
        """
        Search knowledge with tier-based access control
        
        🔮 FUTURE ENHANCEMENT: Add semantic search using vector embeddings
        🔮 FUTURE ENHANCEMENT: Add personalized ranking based on user role
        🔮 FUTURE ENHANCEMENT: Add knowledge recommendation engine
        """
        try:
            user_tier = self.get_user_tier(requesting_user_id)
            user_role = self.get_user_role(requesting_user_id)
            
            accessible_knowledge = []
            query_lower = query.lower()
            
            for entry in self.knowledge_entries.values():
                # Check tier access
                if not self._can_access_knowledge(entry, user_tier, user_role):
                    continue
                
                # Check department filter
                if department and entry.department != department:
                    continue
                
                # Simple text search
                if (query_lower in entry.content.lower() or 
                    any(query_lower in tag.lower() for tag in entry.tags)):
                    
                    # Log access
                    self._log_knowledge_access(entry.id, requesting_user_id)
                    
                    accessible_knowledge.append({
                        'id': entry.id,
                        'content': entry.content,
                        'author_tier': entry.author_tier.name,
                        'created_at': entry.created_at,
                        'department': entry.department,
                        'tags': entry.tags,
                        'relevance_score': self._calculate_relevance(query, entry)
                    })
            
            # Sort by relevance and limit
            accessible_knowledge.sort(key=lambda x: x['relevance_score'], reverse=True)
            
            # 🔮 FUTURE: Add usage analytics tracking
            # 🔮 FUTURE: Add knowledge recommendation suggestions
            
            return accessible_knowledge[:limit]
            
        except Exception as e:
            logger.error(f"Knowledge search failed: {e}")
            return []
    
    def _can_access_knowledge(self, entry: KnowledgeEntry, user_tier: KnowledgeTier, 
                             user_role: Optional[UserRole]) -> bool:
        """
        🔒 STRICT MEMORY ISOLATION: Determine if user can access specific knowledge entry
        
        SECURITY POLICY: "Stay in your lane" - No exceptions!
        - Employee (1) can ONLY see Employee (1) memories
        - Team Lead (2) can see Team Lead (2) and Employee (1) memories  
        - Management (3) can see Management (3), Team Lead (2), Employee (1) memories
        - Senior Mgmt (4) can see tiers 4, 3, 2, 1
        - Executive (5) can see ALL tiers 5, 4, 3, 2, 1
        
        NO CROSS-TIER ACCESS UPWARD - Business secrets protected!
        """
        try:
            # Get user and memory details
            user_tier_value = user_tier.value if hasattr(user_tier, 'value') else user_tier
            memory_tier_value = entry.tier_classification.value if hasattr(entry.tier_classification, 'value') else entry.tier_classification
            user_department = user_role.department if user_role else None
            memory_department = entry.department
            
            # 🔒 STRICT ISOLATION CHECK
            access_allowed = self._isolation_enforcer.can_access_memory(
                user_tier=user_tier_value,
                memory_tier=memory_tier_value,
                user_department=user_department,
                memory_department=memory_department
            )
            
            # 📋 AUDIT THE ACCESS ATTEMPT
            if user_role:
                audit_entry = self._isolation_enforcer.audit_access_attempt(
                    user_id=user_role.user_id,
                    user_tier=user_tier_value,
                    memory_id=entry.id,
                    memory_tier=memory_tier_value,
                    allowed=access_allowed,
                    reason='strict_tier_isolation_policy' if not access_allowed else 'access_granted'
                )
                
                # Store audit trail for compliance
                self._access_audit_log.append(audit_entry)
                
                # Security logging
                if not access_allowed:
                    logger.warning(f"🚫 MEMORY ACCESS DENIED: User {user_role.user_id} (tier {user_tier_value}) "
                                 f"attempted to access memory {entry.id} (tier {memory_tier_value}) - BLOCKED")
                else:
                    logger.debug(f"✅ MEMORY ACCESS GRANTED: User {user_role.user_id} (tier {user_tier_value}) "
                                f"accessing memory {entry.id} (tier {memory_tier_value})")
            
            return access_allowed
            
        except Exception as e:
            logger.error(f"Memory access check failed: {e}")
            # 🛡️ FAIL-SAFE: Deny access on error
            return False
    
    def _classify_knowledge_tier(self, content: str, author_role: UserRole) -> KnowledgeTier:
        """
        Auto-classify knowledge tier based on content and author
        
        🔮 FUTURE ENHANCEMENT: Use ML models for content classification
        🔮 FUTURE ENHANCEMENT: Add industry-specific classification rules
        🔮 FUTURE ENHANCEMENT: Add user feedback to improve classification
        """
        content_lower = content.lower()
        
        # Executive-level indicators
        executive_keywords = [
            'merger', 'acquisition', 'board', 'shareholder', 'strategic plan',
            'budget approval', 'executive decision', 'confidential strategy',
            'competitor analysis', 'market expansion', 'ipo', 'ceo', 'cfo', 'cto'
        ]
        
        # Management-level indicators  
        management_keywords = [
            'department budget', 'hiring plan', 'team restructure', 'performance review',
            'quarterly goals', 'vendor negotiation', 'policy change', 'manager meeting'
        ]
        
        # Check for high-sensitivity content
        if any(keyword in content_lower for keyword in executive_keywords):
            return KnowledgeTier.EXECUTIVE
        
        if any(keyword in content_lower for keyword in management_keywords):
            return KnowledgeTier.SENIOR_MGMT
        
        # Default to author's tier but cap at MIDDLE_MGMT for auto-classification
        # 🔮 FUTURE: Add more sophisticated ML-based classification
        return min(author_role.tier, KnowledgeTier.MIDDLE_MGMT)
    
    def _calculate_sensitivity_score(self, content: str) -> float:
        """
        Calculate content sensitivity score (0.0 to 1.0)
        
        🔮 FUTURE ENHANCEMENT: Use NLP models for sensitivity detection
        🔮 FUTURE ENHANCEMENT: Add company-specific sensitivity rules
        🔮 FUTURE ENHANCEMENT: Add regulatory compliance scoring
        """
        content_lower = content.lower()
        
        # High sensitivity indicators
        high_sensitivity = ['password', 'ssn', 'credit card', 'api key', 'secret', 'confidential']
        medium_sensitivity = ['budget', 'salary', 'contract', 'personal', 'internal']
        
        score = 0.3  # Base score
        
        for keyword in high_sensitivity:
            if keyword in content_lower:
                score += 0.2
        
        for keyword in medium_sensitivity:
            if keyword in content_lower:
                score += 0.1
        
        # 🔮 FUTURE: Add ML-based scoring
        # 🔮 FUTURE: Add context-aware sensitivity detection
        
        return min(score, 1.0)
    
    def _calculate_relevance(self, query: str, entry: KnowledgeEntry) -> float:
        """Calculate search relevance score"""
        # Simple relevance scoring
        query_lower = query.lower()
        content_lower = entry.content.lower()
        
        score = 0.0
        
        # Direct content match
        if query_lower in content_lower:
            score += 0.6
        
        # Tag matches
        for tag in entry.tags:
            if query_lower in tag.lower():
                score += 0.3
        
        # Recency bonus
        days_old = (time.time() - entry.created_at) / 86400
        if days_old < 30:
            score += 0.1
        
        # 🔮 FUTURE: Add semantic similarity using embeddings
        # 🔮 FUTURE: Add user behavior-based ranking
        
        return score
    
    def _log_knowledge_access(self, knowledge_id: str, user_id: str):
        """Log knowledge access for analytics"""
        try:
            entry = self.knowledge_entries.get(knowledge_id)
            if entry:
                entry.access_log.append({
                    'user_id': user_id,
                    'accessed_at': time.time(),
                    'access_type': 'search'
                })
                
                # 🔮 FUTURE: Add detailed analytics tracking
                # 🔮 FUTURE: Add access pattern analysis
                
        except Exception as e:
            logger.error(f"Failed to log access: {e}")
    
    def _generate_knowledge_id(self, content: str, author_id: str) -> str:
        """Generate unique knowledge entry ID"""
        content_hash = hashlib.md5(f"{content}_{author_id}_{time.time()}".encode()).hexdigest()
        return f"kb_{content_hash[:12]}"
    
    # === ANALYTICS AND REPORTING ===
    
    def get_knowledge_analytics(self, requesting_user_id: str) -> Dict:
        """
        Get knowledge analytics for authorized users
        
        🔮 FUTURE ENHANCEMENT: Add predictive analytics for knowledge gaps
        🔮 FUTURE ENHANCEMENT: Add knowledge ROI calculations
        🔮 FUTURE ENHANCEMENT: Add department-specific analytics dashboards
        """
        try:
            user_tier = self.get_user_tier(requesting_user_id)
            
            # Basic analytics available to all users
            analytics = {
                'total_knowledge_entries': len(self.knowledge_entries),
                'user_role_count': len(self.user_roles),
                'knowledge_by_department': defaultdict(int),
                'knowledge_by_tier': defaultdict(int)
            }
            
            # Calculate basic metrics
            for entry in self.knowledge_entries.values():
                if self._can_access_knowledge(entry, user_tier, self.get_user_role(requesting_user_id)):
                    analytics['knowledge_by_department'][entry.department] += 1
                    analytics['knowledge_by_tier'][entry.tier_classification.name] += 1
            
            # Management+ analytics
            if user_tier >= KnowledgeTier.MIDDLE_MGMT:
                analytics.update({
                    'knowledge_flows': self.knowledge_flows[-50:],  # Recent flows
                    'top_contributors': self._get_top_contributors(),
                    'knowledge_access_patterns': self._get_access_patterns()
                })
            
            # Executive analytics
            if user_tier >= KnowledgeTier.EXECUTIVE:
                analytics.update({
                    'retention_analytics': self.retention_analytics,
                    'knowledge_risk_assessment': self._assess_knowledge_risks(),
                    'cross_department_insights': self._get_cross_department_insights()
                })
            
            # 🔮 FUTURE: Add machine learning insights
            # 🔮 FUTURE: Add competitive intelligence analytics
            
            return analytics
            
        except Exception as e:
            logger.error(f"Analytics generation failed: {e}")
            return {}
    
    def _get_top_contributors(self) -> List[Dict]:
        """Get top knowledge contributors"""
        contributors = defaultdict(int)
        
        for entry in self.knowledge_entries.values():
            contributors[entry.author_id] += 1
        
        top_contributors = []
        for user_id, count in sorted(contributors.items(), key=lambda x: x[1], reverse=True)[:10]:
            role = self.get_user_role(user_id)
            if role:
                top_contributors.append({
                    'user_id': user_id,
                    'email': role.email,
                    'department': role.department,
                    'contribution_count': count
                })
        
        return top_contributors
    
    def _get_access_patterns(self) -> Dict:
        """Analyze knowledge access patterns"""
        patterns = {
            'most_accessed': [],
            'recent_trends': [],
            'department_activity': defaultdict(int)
        }
        
        # Analyze access logs
        for entry in self.knowledge_entries.values():
            access_count = len(entry.access_log)
            if access_count > 0:
                patterns['most_accessed'].append({
                    'knowledge_id': entry.id,
                    'access_count': access_count,
                    'department': entry.department
                })
                patterns['department_activity'][entry.department] += access_count
        
        # Sort most accessed
        patterns['most_accessed'].sort(key=lambda x: x['access_count'], reverse=True)
        patterns['most_accessed'] = patterns['most_accessed'][:20]
        
        # 🔮 FUTURE: Add time-series analysis
        # 🔮 FUTURE: Add predictive access modeling
        
        return patterns
    
    def _assess_knowledge_risks(self) -> Dict:
        """Assess knowledge retention risks"""
        risks = {
            'single_point_of_failure': [],
            'knowledge_concentration': {},
            'retirement_risk': []
        }
        
        # Find knowledge concentrated in single users
        knowledge_by_author = defaultdict(list)
        for entry in self.knowledge_entries.values():
            knowledge_by_author[entry.author_id].append(entry)
        
        for author_id, entries in knowledge_by_author.items():
            if len(entries) > 10:  # High concentration threshold
                role = self.get_user_role(author_id)
                if role:
                    risks['single_point_of_failure'].append({
                        'user_id': author_id,
                        'email': role.email,
                        'knowledge_count': len(entries),
                        'departments': list(set(e.department for e in entries))
                    })
        
        # 🔮 FUTURE: Add predictive risk modeling
        # 🔮 FUTURE: Add knowledge redundancy analysis
        
        return risks
    
    def _get_cross_department_insights(self) -> Dict:
        """Get insights across departments"""
        insights = {
            'knowledge_sharing_matrix': defaultdict(lambda: defaultdict(int)),
            'collaboration_opportunities': [],
            'knowledge_gaps': []
        }
        
        # Analyze cross-department knowledge flow
        for entry in self.knowledge_entries.values():
            author_role = self.get_user_role(entry.author_id)
            if author_role:
                for access_log in entry.access_log:
                    accessor_role = self.get_user_role(access_log['user_id'])
                    if accessor_role and accessor_role.department != author_role.department:
                        insights['knowledge_sharing_matrix'][author_role.department][accessor_role.department] += 1
        
        # 🔮 FUTURE: Add knowledge gap detection
        # 🔮 FUTURE: Add collaboration recommendation engine
        
        return insights
    
    # === INTEGRATION WITH EXISTING MEMORY SYSTEM ===
    
    def enhance_memory_context(self, prompt: str, user_id: str, persona_id: str = "default") -> str:
        """
        Enhance existing memory context with hierarchical knowledge
        Integrates seamlessly with existing enhanced_memory_manager.py
        
        🔮 FUTURE ENHANCEMENT: Add context relevance scoring
        🔮 FUTURE ENHANCEMENT: Add persona-specific knowledge filtering
        🔮 FUTURE ENHANCEMENT: Add real-time knowledge updates
        """
        try:
            # Get basic context from existing memory manager
            base_context = ""
            if self.memory_manager:
                base_context = self.memory_manager.inject_context(prompt, persona_id, "chat")
            
            # Add hierarchical knowledge context
            relevant_knowledge = self.search_knowledge(prompt, user_id, limit=5)
            
            if relevant_knowledge:
                knowledge_context = "\n[Enterprise Knowledge Context]\n"
                for i, knowledge in enumerate(relevant_knowledge[:3]):  # Top 3 most relevant
                    knowledge_context += f"{i+1}. {knowledge['content'][:200]}...\n"
                
                # 🔮 FUTURE: Add knowledge source attribution
                # 🔮 FUTURE: Add confidence scoring for knowledge relevance
                
                return f"{base_context}\n{knowledge_context}\n[Current Request]\n{prompt}"
            
            return base_context
            
        except Exception as e:
            logger.error(f"Context enhancement failed: {e}")
            return prompt
    
    # === SYSTEM MAINTENANCE ===
    
    def optimize_knowledge_storage(self) -> Dict:
        """
        Optimize knowledge storage and cleanup old entries
        
        🔮 FUTURE ENHANCEMENT: Add intelligent archiving based on access patterns
        🔮 FUTURE ENHANCEMENT: Add knowledge compression for old entries
        🔮 FUTURE ENHANCEMENT: Add automated backup and recovery
        """
        try:
            stats = {
                'entries_before': len(self.knowledge_entries),
                'entries_archived': 0,
                'entries_deleted': 0
            }
            
            # Archive old, unused knowledge
            cutoff_time = time.time() - (365 * 24 * 60 * 60)  # 1 year
            
            entries_to_remove = []
            for entry_id, entry in self.knowledge_entries.items():
                if entry.created_at < cutoff_time and len(entry.access_log) == 0:
                    entries_to_remove.append(entry_id)
            
            # Remove old entries
            for entry_id in entries_to_remove:
                del self.knowledge_entries[entry_id]
                stats['entries_deleted'] += 1
            
            stats['entries_after'] = len(self.knowledge_entries)
            
            # Save optimized data
            self._save_enterprise_data()
            
            # 🔮 FUTURE: Add intelligent archiving to cold storage
            # 🔮 FUTURE: Add knowledge deduplication
            
            logger.info(f"Knowledge optimization complete: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"Knowledge optimization failed: {e}")
            return {'error': str(e)}
    
    # === SECURITY & AUDIT FEATURES ===
    
    def get_access_audit_log(self, requesting_user_id: str, limit: int = 100) -> List[Dict]:
        """
        Get access audit log for security monitoring (Management+ only)
        
        🔒 SECURITY FEATURE: Track all memory access attempts for compliance
        """
        try:
            user_tier = self.get_user_tier(requesting_user_id)
            
            # Only management and above can see audit logs
            if user_tier < KnowledgeTier.MIDDLE_MGMT:
                logger.warning(f"🚫 AUDIT ACCESS DENIED: User {requesting_user_id} (tier {user_tier.name}) "
                             f"attempted to access audit logs - insufficient privileges")
                return []
            
            # Return recent audit entries
            recent_entries = self._access_audit_log[-limit:] if limit > 0 else self._access_audit_log
            
            logger.info(f"📋 AUDIT LOG ACCESS: User {requesting_user_id} accessed {len(recent_entries)} audit entries")
            return recent_entries
            
        except Exception as e:
            logger.error(f"Audit log access failed: {e}")
            return []
    
    def get_user_access_summary(self, user_id: str) -> Dict:
        """
        Get summary of what a user can access (for transparency)
        
        🔒 SECURITY FEATURE: Help users understand their access boundaries
        """
        try:
            user_role = self.get_user_role(user_id)
            if not user_role:
                return {'error': 'User role not found'}
            
            user_tier = user_role.tier.value
            
            # Get access summary from isolation enforcer
            access_summary = self._isolation_enforcer.get_access_summary(
                user_tier=user_tier,
                user_department=user_role.department
            )
            
            # Add user-specific details
            access_summary.update({
                'user_id': user_id,
                'user_email': user_role.email,
                'user_title': user_role.title,
                'user_department': user_role.department,
                'accessible_knowledge_count': len([
                    entry for entry in self.knowledge_entries.values()
                    if self._can_access_knowledge(entry, user_role.tier, user_role)
                ])
            })
            
            return access_summary
            
        except Exception as e:
            logger.error(f"Access summary generation failed: {e}")
            return {'error': str(e)}
    
    def validate_memory_isolation(self) -> Dict:
        """
        Validate that memory isolation is working correctly
        
        🔒 SECURITY FEATURE: System integrity check
        """
        try:
            validation_results = {
                'isolation_enforcer_valid': True,
                'tier_boundaries_valid': True,
                'access_matrix_valid': True,
                'audit_system_active': True,
                'issues': [],
                'test_results': []
            }
            
            # Validate isolation enforcer
            if not hasattr(self, '_isolation_enforcer'):
                validation_results['isolation_enforcer_valid'] = False
                validation_results['issues'].append('Memory isolation enforcer not initialized')
            
            # Validate tier boundaries
            tier_validation = self._isolation_enforcer.validate_tier_boundaries()
            if not tier_validation['valid']:
                validation_results['tier_boundaries_valid'] = False
                validation_results['issues'].extend(tier_validation['issues'])
            
            # Test access matrix
            test_cases = [
                {'user_tier': 1, 'memory_tier': 2, 'expected': False},  # Employee cannot access Team Lead
                {'user_tier': 2, 'memory_tier': 1, 'expected': True},   # Team Lead can access Employee
                {'user_tier': 3, 'memory_tier': 5, 'expected': False},  # Management cannot access Executive
                {'user_tier': 5, 'memory_tier': 1, 'expected': True},   # Executive can access Employee
            ]
            
            for test in test_cases:
                result = self._isolation_enforcer.can_access_memory(
                    user_tier=test['user_tier'],
                    memory_tier=test['memory_tier']
                )
                test_passed = result == test['expected']
                
                validation_results['test_results'].append({
                    'test': f"Tier {test['user_tier']} accessing Tier {test['memory_tier']}",
                    'expected': test['expected'],
                    'actual': result,
                    'passed': test_passed
                })
                
                if not test_passed:
                    validation_results['access_matrix_valid'] = False
                    validation_results['issues'].append(
                        f"Access matrix test failed: Tier {test['user_tier']} -> Tier {test['memory_tier']}"
                    )
            
            # Check audit system
            if not hasattr(self, '_access_audit_log'):
                validation_results['audit_system_active'] = False
                validation_results['issues'].append('Audit logging system not active')
            
            # Overall validation
            validation_results['overall_valid'] = (
                validation_results['isolation_enforcer_valid'] and
                validation_results['tier_boundaries_valid'] and
                validation_results['access_matrix_valid'] and
                validation_results['audit_system_active']
            )
            
            if validation_results['overall_valid']:
                logger.info("✅ Memory isolation validation passed - system secure")
            else:
                logger.error(f"❌ Memory isolation validation failed: {validation_results['issues']}")
            
            return validation_results
            
        except Exception as e:
            logger.error(f"Memory isolation validation failed: {e}")
            return {'error': str(e), 'overall_valid': False}
