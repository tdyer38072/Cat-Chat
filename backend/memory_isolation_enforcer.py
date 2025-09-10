#!/usr/bin/env python3
"""
CAT CHAT Memory Isolation Enforcer
Purpose: Bulletproof tier-based memory isolation - strict \"stay in your lane\" policy
Integration: Enhanced security layer for hierarchical brain manager
"""

import logging
from typing import Dict, List, Any, Optional
from enum import IntEnum
from dataclasses import dataclass

logger = logging.getLogger(__name__)

class MemoryIsolationEnforcer:
    """
    Enforces strict memory isolation between tiers - \"stay in your lane\"
    
    SECURITY PRINCIPLE: Lower tier users CANNOT access higher tier memories
    - Employee (1) can ONLY see Employee (1) memories
    - Team Lead (2) can see Team Lead (2) and Employee (1) memories  
    - Management (3) can see Management (3), Team Lead (2), Employee (1) memories
    - Senior Mgmt (4) can see tiers 4, 3, 2, 1
    - Executive (5) can see ALL tiers 5, 4, 3, 2, 1
    
    NO EXCEPTIONS - Business secrets stay protected!
    """
    
    def __init__(self):
        # Strict tier isolation matrix
        self.access_matrix = {
            1: [1],           # Employee: Only employee memories
            2: [1, 2],        # Team Lead: Employee + Team Lead memories  
            3: [1, 2, 3],     # Management: Employee + Team Lead + Management memories
            4: [1, 2, 3, 4],  # Senior Mgmt: All below + Senior Mgmt memories
            5: [1, 2, 3, 4, 5] # Executive: ALL memories
        }
        
        logger.info("🔒 Memory Isolation Enforcer initialized - strict tier separation active")
    
    def can_access_memory(self, user_tier: int, memory_tier: int, 
                         user_department: str = None, memory_department: str = None,
                         special_access: List[str] = None) -> bool:
        """
        Determine if user can access specific memory with strict isolation
        
        Args:
            user_tier: User's knowledge tier (1-5)
            memory_tier: Memory's classification tier (1-5)
            user_department: User's department (optional for department isolation)
            memory_department: Memory's department (optional for department isolation)
            special_access: Special access groups (future enhancement)
        
        Returns:
            bool: True if access allowed, False if blocked
        """
        try:
            # === STRICT TIER CHECK ===
            # Users can ONLY access memories at or below their tier level
            allowed_tiers = self.access_matrix.get(user_tier, [])
            
            if memory_tier not in allowed_tiers:
                logger.warning(f"🚫 MEMORY ACCESS DENIED: User tier {user_tier} cannot access tier {memory_tier} memory")
                return False
            
            # === DEPARTMENT ISOLATION (Optional) ===
            # If both departments specified, enforce department boundaries
            if user_department and memory_department:
                # Executive tier (5) can access all departments
                if user_tier >= 5:
                    return True
                
                # Senior Management (4) can access their department + general
                if user_tier >= 4:
                    if memory_department in [user_department, 'general', 'company']:
                        return True
                    else:
                        logger.warning(f"🚫 DEPARTMENT ACCESS DENIED: User dept '{user_department}' cannot access dept '{memory_department}' memory")
                        return False
                
                # Management and below: strict department boundaries
                if user_tier <= 3:
                    if memory_department == user_department or memory_department in ['general']:
                        return True
                    else:
                        logger.warning(f"🚫 DEPARTMENT ACCESS DENIED: User dept '{user_department}' cannot access dept '{memory_department}' memory")
                        return False
            
            # === ACCESS GRANTED ===
            logger.debug(f"✅ MEMORY ACCESS GRANTED: User tier {user_tier} accessing tier {memory_tier} memory")
            return True
            
        except Exception as e:
            logger.error(f"Memory access check failed: {e}")
            # Fail-safe: deny access on error
            return False
    
    def filter_memories_by_access(self, memories: List[Dict], user_tier: int, 
                                 user_department: str = None) -> List[Dict]:
        """
        Filter list of memories based on user's access rights
        
        Args:
            memories: List of memory entries with 'tier' and 'department' fields
            user_tier: User's knowledge tier
            user_department: User's department
        
        Returns:
            List[Dict]: Filtered memories user can access
        """
        accessible_memories = []
        blocked_count = 0
        
        for memory in memories:
            memory_tier = memory.get('tier', 1)
            memory_department = memory.get('department', 'general')
            
            if self.can_access_memory(user_tier, memory_tier, user_department, memory_department):
                accessible_memories.append(memory)
            else:
                blocked_count += 1
        
        if blocked_count > 0:
            logger.info(f"🔒 Filtered {blocked_count} memories due to tier/department restrictions")
        
        return accessible_memories
    
    def get_accessible_tiers(self, user_tier: int) -> List[int]:
        """Get list of memory tiers user can access"""
        return self.access_matrix.get(user_tier, [])
    
    def get_access_summary(self, user_tier: int, user_department: str = None) -> Dict:
        """
        Get summary of what user can access
        
        Returns:
            Dict: Access summary for user
        """
        accessible_tiers = self.get_accessible_tiers(user_tier)
        
        tier_names = {
            1: "Employee",
            2: "Team Lead", 
            3: "Management",
            4: "Senior Management",
            5: "Executive"
        }
        
        summary = {
            'user_tier': user_tier,
            'user_tier_name': tier_names.get(user_tier, 'Unknown'),
            'accessible_tiers': accessible_tiers,
            'accessible_tier_names': [tier_names.get(t, f'Tier {t}') for t in accessible_tiers],
            'department_access': 'all' if user_tier >= 5 else 'own_department' if user_tier <= 3 else 'limited_cross_department',
            'total_tiers_available': len(accessible_tiers),
            'isolation_policy': 'strict'
        }
        
        return summary
    
    def audit_access_attempt(self, user_id: str, user_tier: int, memory_id: str, 
                           memory_tier: int, allowed: bool, reason: str = None) -> Dict:
        """
        Create audit log entry for access attempt
        
        Args:
            user_id: User attempting access
            user_tier: User's tier level
            memory_id: Memory being accessed
            memory_tier: Memory's tier level  
            allowed: Whether access was granted
            reason: Reason for denial (if applicable)
        
        Returns:
            Dict: Audit log entry
        """
        audit_entry = {
            'timestamp': time.time(),
            'user_id': user_id,
            'user_tier': user_tier,
            'memory_id': memory_id,
            'memory_tier': memory_tier,
            'access_granted': allowed,
            'access_type': 'memory_access',
            'reason': reason,
            'policy': 'strict_tier_isolation'
        }
        
        # Log security events
        if not allowed:
            logger.warning(f"🚫 SECURITY: User {user_id} (tier {user_tier}) denied access to memory {memory_id} (tier {memory_tier}) - {reason}")
        else:
            logger.debug(f"✅ SECURITY: User {user_id} (tier {user_tier}) granted access to memory {memory_id} (tier {memory_tier})")
        
        return audit_entry
    
    def validate_tier_boundaries(self) -> Dict:
        """
        Validate that tier boundaries are properly configured
        
        Returns:
            Dict: Validation results
        """
        validation = {
            'valid': True,
            'issues': [],
            'tier_matrix': self.access_matrix
        }
        
        # Check that each tier can only access lower or equal tiers
        for tier, accessible in self.access_matrix.items():
            for accessible_tier in accessible:
                if accessible_tier > tier:
                    validation['valid'] = False
                    validation['issues'].append(f"Tier {tier} should not access tier {accessible_tier}")
        
        # Check that tier 1 can only access tier 1
        if self.access_matrix.get(1) != [1]:
            validation['valid'] = False
            validation['issues'].append("Employee tier (1) should only access employee memories")
        
        # Check that tier 5 can access all tiers
        if self.access_matrix.get(5) != [1, 2, 3, 4, 5]:
            validation['valid'] = False
            validation['issues'].append("Executive tier (5) should access all tier memories")
        
        if validation['valid']:
            logger.info("✅ Tier boundary validation passed - strict isolation maintained")
        else:
            logger.error(f"❌ Tier boundary validation failed: {validation['issues']}")
        
        return validation

# Enhanced access control for hierarchical brain manager
def enforce_strict_memory_isolation(original_can_access_method):
    """
    Decorator to enforce strict memory isolation on the _can_access_knowledge method
    """
    def wrapper(self, entry, user_tier, user_role):
        # Initialize isolation enforcer if not exists
        if not hasattr(self, '_isolation_enforcer'):
            self._isolation_enforcer = MemoryIsolationEnforcer()
        
        # Get user and memory details
        user_tier_value = user_tier.value if hasattr(user_tier, 'value') else user_tier
        memory_tier_value = entry.tier_classification.value if hasattr(entry.tier_classification, 'value') else entry.tier_classification
        user_department = user_role.department if user_role else None
        memory_department = entry.department
        
        # Strict isolation check
        access_allowed = self._isolation_enforcer.can_access_memory(
            user_tier=user_tier_value,
            memory_tier=memory_tier_value,
            user_department=user_department,
            memory_department=memory_department
        )
        
        # Audit the access attempt
        if hasattr(user_role, 'user_id'):
            audit_entry = self._isolation_enforcer.audit_access_attempt(
                user_id=user_role.user_id,
                user_tier=user_tier_value,
                memory_id=entry.id,
                memory_tier=memory_tier_value,
                allowed=access_allowed,
                reason='tier_isolation_policy' if not access_allowed else None
            )
            
            # Store audit trail
            if not hasattr(self, '_access_audit_log'):
                self._access_audit_log = []
            self._access_audit_log.append(audit_entry)
        
        return access_allowed
    
    return wrapper

import time  # Import needed for audit timestamps
