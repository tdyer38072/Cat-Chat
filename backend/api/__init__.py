#!/usr/bin/env python3
"""
CAT CHAT v3.0 - API Package Initializer
This module provides clean import structure for the API package
"""

import logging

logger = logging.getLogger(__name__)

# API module information
API_VERSION = "v3.0"
API_MODULES = [
    "chat_routes",
    "health_routes", 
    "memory_routes",
    "persona_routes",
    "theme_routes",
    "settings_routes",
    "feedback_routes"
]

logger.info(f"CAT CHAT API {API_VERSION} initialized")
