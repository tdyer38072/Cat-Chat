#!/usr/bin/env python3
"""
CAT CHAT Enterprise Brain Module
Hierarchical business intelligence with role-based knowledge management
"""

from .hierarchical_brain_manager import HierarchicalBrainManager
from .knowledge_tier_system import KnowledgeTier, UserRole, KnowledgeFilter
from .collaboration_engine import CollaborationEngine
from .knowledge_retention import KnowledgeRetentionEngine

__all__ = [
    'HierarchicalBrainManager',
    'KnowledgeTier', 
    'UserRole',
    'KnowledgeFilter',
    'CollaborationEngine',
    'KnowledgeRetentionEngine'
]

__version__ = "1.0.0"
