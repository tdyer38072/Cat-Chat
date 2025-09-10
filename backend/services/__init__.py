#!/usr/bin/env python3
"""
CAT CHAT v3.0 - Services Module Initializer
This module provides a clean import structure for the services package
"""

import os
import sys
import logging

# Add current directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

logger = logging.getLogger(__name__)

def get_available_services():
    """Get list of available services"""
    services = []
    
    try:
        from .ai_service import get_ai_service
        services.append("ai_service")
    except ImportError:
        logger.warning("AI service not available")
    
    try:
        from .memory_service import get_memory_service
        services.append("memory_service")
    except ImportError:
        logger.warning("Memory service not available")
    
    return services

# Service availability flags
SERVICES_AVAILABLE = get_available_services()

logger.info(f"Services initialized: {SERVICES_AVAILABLE}")
