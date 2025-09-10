"""
FlameWriter Pro Plugin for CAT CHAT
Integrates with the FlameWriter engine for content creation
"""

import asyncio
from flamewriter_engine import FlameWriterFireLane

class FlameWriterPlugin:
    """FlameWriter plugin interface for CAT CHAT"""
    
    def __init__(self):
        self.firelane = FlameWriterFireLane()
        self.plugin_id = "flamewriter_pro"
        self.plugin_name = "FlameWriter Pro"
        self.version = "1.0.0"
    
    def get_config(self):
        """Return plugin configuration for CAT CHAT"""
        return self.firelane.get_firelane_config()
    
    async def execute(self, form_data, chat_context=""):
        """Execute FlameWriter content creation"""
        return await self.firelane.execute_firelane(form_data, chat_context)
    
    async def create_batch_job(self, config):
        """Create batch automation job"""
        return await self.firelane.create_batch_job(config)
    
    def get_plugin_info(self):
        """Return plugin information"""
        return {
            'id': self.plugin_id,
            'name': self.plugin_name,
            'version': self.version,
            'description': 'The Ultimate Content Creation Empire - AI-powered writing automation',
            'category': 'Content Creation',
            'price': 199.99,
            'license': 'lifetime_commercial_resale',
            'features': self.firelane.lane_info['features']
        }

# Plugin factory function for CAT CHAT
def create_plugin():
    """Create FlameWriter plugin instance"""
    return FlameWriterPlugin()

# Legacy compatibility
def run_flamewriter(inputs):
    """Legacy function for backwards compatibility"""
    plugin = FlameWriterPlugin()
    
    # Convert old input format to new format
    form_data = {
        'content_type': inputs.get('mode', 'Blog Post'),
        'topic': inputs.get('topic', ''),
        'audience': inputs.get('audience', 'general audience'),
        'tone': inputs.get('tone', 'Professional'),
        'goal': inputs.get('goal', ''),
        'seed_notes': inputs.get('description', ''),
        'length': inputs.get('length', 'Medium (1000-2500 words)'),
        'variation_count': 1,
        'include_images': inputs.get('include_images', False),
        'image_count': inputs.get('image_count', 3),
        'export_formats': ['DOCX', 'PDF']
    }
    
    # Run synchronously for legacy compatibility
    try:
        result = asyncio.run(plugin.execute(form_data))
        
        # Convert to legacy format
        if result['success']:
            return {
                'status': 'success',
                'content': result['variations'][0]['preview'] if result['variations'] else '',
                'export_paths': result['export_summary']['file_locations'],
                'metadata': {
                    'word_count': result['content_stats']['average_word_count'],
                    'quality_score': result['content_stats']['average_quality_score'],
                    'model_used': result['model_recommendation']['recommended']
                }
            }
        else:
            return {
                'status': 'error',
                'error': result['error']
            }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }
