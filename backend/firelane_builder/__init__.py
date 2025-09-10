#!/usr/bin/env python3
"""
CAT CHAT Firelane Builder Package
Purpose: Visual workflow automation builder
"""

from .firelane_manager import FirelaneManager, get_firelane_manager

__version__ = "1.0.0"
__author__ = "CAT CHAT Team"
__description__ = "Visual drag-and-drop workflow automation builder for CAT CHAT"

__all__ = [
    'FirelaneManager',
    'get_firelane_manager'
]
