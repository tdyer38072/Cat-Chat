#!/usr/bin/env python3
"""
Production Error Handler
Centralized error handling for CAT CHAT
"""

import logging
import traceback
from datetime import datetime
from typing import Dict, Any, Optional
from flask import jsonify, request

logger = logging.getLogger(__name__)

class ProductionErrorHandler:
    """Production-ready error handling system"""
    
    def __init__(self, debug_mode: bool = False):
        self.debug_mode = debug_mode
        self.error_count = 0
        self.error_history = []
    
    def handle_error(self, error: Exception, context: str = None) -> Dict[str, Any]:
        """Handle and log errors with context"""
        self.error_count += 1
        
        error_info = {
            'timestamp': datetime.now().isoformat(),
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context,
            'error_id': f"err_{self.error_count}_{int(datetime.now().timestamp())}"
        }
        
        # Add stack trace in debug mode
        if self.debug_mode:
            error_info['stack_trace'] = traceback.format_exc()
        
        # Add request context if available
        try:
            if request:
                error_info['request_info'] = {
                    'method': request.method,
                    'path': request.path,
                    'remote_addr': request.remote_addr,
                    'user_agent': request.headers.get('User-Agent', '')
                }
        except RuntimeError:
            # No request context available
            pass
        
        # Log the error
        logger.error(f"Error {error_info['error_id']}: {error_info['error_message']}")
        if self.debug_mode:
            logger.debug(f"Stack trace: {error_info.get('stack_trace', 'N/A')}")
        
        # Store in history (keep last 100)
        self.error_history.append(error_info)
        if len(self.error_history) > 100:
            self.error_history = self.error_history[-100:]
        
        return error_info
    
    def create_error_response(self, error: Exception, context: str = None, 
                            status_code: int = 500) -> tuple:
        """Create standardized error response"""
        error_info = self.handle_error(error, context)
        
        response_data = {
            'success': False,
            'error': error_info['error_type'],
            'message': error_info['error_message'] if self.debug_mode else 'An error occurred',
            'error_id': error_info['error_id'],
            'timestamp': error_info['timestamp']
        }
        
        # Add debug information if in debug mode
        if self.debug_mode:
            response_data['debug_info'] = {
                'context': context,
                'stack_trace': error_info.get('stack_trace')
            }
        
        return jsonify(response_data), status_code
    
    def get_error_stats(self) -> Dict[str, Any]:
        """Get error statistics"""
        recent_errors = [
            err for err in self.error_history 
            if (datetime.now() - datetime.fromisoformat(err['timestamp'])).total_seconds() < 3600
        ]
        
        return {
            'total_errors': self.error_count,
            'recent_errors_1h': len(recent_errors),
            'error_history_count': len(self.error_history),
            'debug_mode': self.debug_mode
        }

# Global error handler instance
error_handler = ProductionErrorHandler()

def get_error_handler() -> ProductionErrorHandler:
    """Get the global error handler instance"""
    return error_handler

def handle_api_error(error: Exception, context: str = None) -> tuple:
    """Quick function for handling API errors"""
    return error_handler.create_error_response(error, context)
