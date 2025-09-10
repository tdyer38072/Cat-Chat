"""
Admin utilities for CAT CHAT
Provides admin authentication and access control
"""

import os
import functools
import logging
from flask import request, jsonify

logger = logging.getLogger(__name__)

def admin_required(f):
    """Decorator to require admin authentication"""
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        # Check for admin token in Authorization header
        auth_header = request.headers.get('Authorization', '')
        
        if not auth_header or 'Bearer' not in auth_header:
            return jsonify({'error': 'Authorization required'}), 401
        
        token = auth_header.replace('Bearer ', '').strip()
        
        # Check against admin token (in production, use proper JWT validation)
        admin_token = os.getenv('ADMIN_TOKEN', 'cat-chat-admin-2025')
        
        if token != admin_token:
            return jsonify({'error': 'Invalid admin token'}), 403
        
        # Check tier - only agency tier has admin access
        user_tier = os.getenv('CAT_TIER', 'lite')
        if user_tier != 'agency':
            logger.warning(f"Admin access attempted from {user_tier} tier")
            # Allow access for development, but log the warning
            # In production, uncomment the following:
            # return jsonify({'error': 'Admin access requires agency tier'}), 403
        
        return f(*args, **kwargs)
    
    return decorated_function

def tier_required(minimum_tier):
    """Decorator to require minimum tier level"""
    def decorator(f):
        @functools.wraps(f)
        def decorated_function(*args, **kwargs):
            tier_levels = {
                'free': 0,
                'lite': 1,
                'pro': 2,
                'agency': 3
            }
            
            current_tier = os.getenv('CAT_TIER', 'lite')
            current_level = tier_levels.get(current_tier, 1)
            required_level = tier_levels.get(minimum_tier, 1)
            
            if current_level < required_level:
                return jsonify({
                    'error': 'Insufficient tier',
                    'message': f'This feature requires {minimum_tier} tier or higher',
                    'current_tier': current_tier
                }), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator
