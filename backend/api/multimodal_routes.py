#!/usr/bin/env python3
"""
CAT CHAT Multi-Modal API Routes
Purpose: REST API for image/video processing
Strategy: Local-first with plugin enhancement
"""

import os
import json
import logging
from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
from pathlib import Path
import time
from typing import Dict, Any

from ai_advanced.multi_modal import get_multimodal_core

logger = logging.getLogger(__name__)

# Create Multi-Modal Blueprint
multimodal_bp = Blueprint('multimodal', __name__, url_prefix='/api/multimodal')

# Configuration
UPLOAD_FOLDER = Path("data/uploads")
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
ALLOWED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def allowed_file(filename):
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS

# === SYSTEM STATUS ===

@multimodal_bp.route('/health', methods=['GET'])
def multimodal_health():
    """Check Multi-Modal system health and capabilities"""
    try:
        core = get_multimodal_core()
        capabilities = core.get_capabilities()
        
        return jsonify({
            "status": "healthy",
            "multimodal_system": {
                "available": True,
                "local_processing": True,
                "ai_enhancement": any(capabilities["ai_enhanced_capabilities"].values()),
                "capabilities": capabilities
            },
            "features": {
                "image_analysis": True,
                "image_generation": True,
                "image_enhancement": True,
                "video_creation": True,
                "ai_plugins": capabilities["available_plugins"]
            },
            "timestamp": time.time()
        })
    except Exception as e:
        logger.error(f"Multi-modal health check failed: {e}")
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@multimodal_bp.route('/capabilities', methods=['GET'])
def get_capabilities():
    """Get detailed system capabilities"""
    try:
        core = get_multimodal_core()
        capabilities = core.get_capabilities()
        
        return jsonify({
            "success": True,
            "capabilities": capabilities,
            "available_styles": {
                "image_generation": [
                    "text_card", "gradient", "pattern", 
                    "quote_card", "logo_placeholder"
                ],
                "video_creation": [
                    "slideshow", "text_video", "ai_avatar", "ai_video"
                ],
                "image_enhancement": [
                    "auto", "brightness", "contrast", 
                    "sharpness", "blur"
                ]
            }
        })
    except Exception as e:
        logger.error(f"Error getting capabilities: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === IMAGE PROCESSING ===

@multimodal_bp.route('/image/upload', methods=['POST'])
def upload_image():
    """Upload image for processing"""
    try:
        if 'image' not in request.files:
            return jsonify({
                "success": False,
                "error": "No image file provided"
            }), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({
                "success": False,
                "error": "No file selected"
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                "success": False,
                "error": f"File type not allowed. Supported: {', '.join(ALLOWED_EXTENSIONS)}"
            }), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = int(time.time())
        filename = f"{timestamp}_{filename}"
        filepath = UPLOAD_FOLDER / filename
        
        file.save(filepath)
        
        return jsonify({
            "success": True,
            "filename": filename,
            "filepath": str(filepath),
            "url": f"/api/multimodal/image/file/{filename}",
            "uploaded_at": time.time()
        })
        
    except Exception as e:
        logger.error(f"Image upload failed: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@multimodal_bp.route('/image/analyze', methods=['POST'])
def analyze_image():
    """Analyze uploaded image"""
    try:
        data = request.get_json()
        if not data or 'filepath' not in data:
            return jsonify({
                "success": False,
                "error": "Image filepath required"
            }), 400
        
        filepath = data['filepath']
        if not Path(filepath).exists():
            return jsonify({
                "success": False,
                "error": "Image file not found"
            }), 404
        
        core = get_multimodal_core()
        result = core.process_image(filepath, task="analyze")
        
        return jsonify({
            "success": True,
            "analysis": result
        })
        
    except Exception as e:
        logger.error(f"Image analysis failed: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@multimodal_bp.route('/image/enhance', methods=['POST'])
def enhance_image():
    """Enhance uploaded image"""
    try:
        data = request.get_json()
        if not data or 'filepath' not in data:
            return jsonify({
                "success": False,
                "error": "Image filepath required"
            }), 400
        
        filepath = data['filepath']
        enhancement_type = data.get('enhancement_type', 'auto')
        
        if not Path(filepath).exists():
            return jsonify({
                "success": False,
                "error": "Image file not found"
            }), 404
        
        core = get_multimodal_core()
        result = core.process_image(filepath, task="enhance")
        
        return jsonify({
            "success": True,
            "enhancement": result
        })
        
    except Exception as e:
        logger.error(f"Image enhancement failed: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === IMAGE GENERATION ===

@multimodal_bp.route('/image/generate', methods=['POST'])
def generate_image():
    """Generate image from text prompt"""
    try:
        data = request.get_json()
        if not data or 'prompt' not in data:
            return jsonify({
                "success": False,
                "error": "Text prompt required"
            }), 400
        
        prompt = data['prompt']
        style = data.get('style', 'text_card')
        
        core = get_multimodal_core()
        result = core.generate_content(prompt, content_type="image", style=style)
        
        return jsonify({
            "success": True,
            "generation": result
        })
        
    except Exception as e:
        logger.error(f"Image generation failed: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === VIDEO CREATION ===

@multimodal_bp.route('/video/create', methods=['POST'])
def create_video():
    """Create video from content"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "Request data required"
            }), 400
        
        video_type = data.get('type', 'slideshow')
        content = data.get('content')
        
        if not content:
            return jsonify({
                "success": False,
                "error": "Content required (text or image list)"
            }), 400
        
        core = get_multimodal_core()
        result = core.generate_content(content, content_type="video", style=video_type)
        
        return jsonify({
            "success": True,
            "video": result
        })
        
    except Exception as e:
        logger.error(f"Video creation failed: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@multimodal_bp.route('/video/slideshow', methods=['POST'])
def create_slideshow():
    """Create slideshow video from images"""
    try:
        data = request.get_json()
        if not data or 'images' not in data:
            return jsonify({
                "success": False,
                "error": "Image list required"
            }), 400
        
        images = data['images']
        duration_per_slide = data.get('duration_per_slide', 3)
        
        if not isinstance(images, list) or len(images) == 0:
            return jsonify({
                "success": False,
                "error": "At least one image required"
            }), 400
        
        # Validate image files exist
        valid_images = []
        for img_path in images:
            if Path(img_path).exists():
                valid_images.append(img_path)
        
        if not valid_images:
            return jsonify({
                "success": False,
                "error": "No valid image files found"
            }), 404
        
        core = get_multimodal_core()
        result = core.processor.local_video.create_slideshow_video(valid_images, duration_per_slide)
        
        return jsonify({
            "success": True,
            "slideshow": result
        })
        
    except Exception as e:
        logger.error(f"Slideshow creation failed: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === FILE SERVING ===

@multimodal_bp.route('/image/file/<filename>', methods=['GET'])
def serve_uploaded_image(filename):
    """Serve uploaded image files"""
    try:
        filepath = UPLOAD_FOLDER / filename
        if not filepath.exists():
            return jsonify({
                "error": "File not found"
            }), 404
        
        return send_file(filepath)
        
    except Exception as e:
        logger.error(f"Error serving image: {e}")
        return jsonify({
            "error": str(e)
        }), 500

@multimodal_bp.route('/generated/<filename>', methods=['GET'])
def serve_generated_content(filename):
    """Serve generated content files"""
    try:
        filepath = Path("data/generated_media") / filename
        if not filepath.exists():
            return jsonify({
                "error": "File not found"
            }), 404
        
        return send_file(filepath)
        
    except Exception as e:
        logger.error(f"Error serving generated content: {e}")
        return jsonify({
            "error": str(e)
        }), 500

# === WORKFLOW INTEGRATION ===

@multimodal_bp.route('/workflow/process', methods=['POST'])
def process_workflow_step():
    """Process multi-modal step in Firelane workflow"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "Workflow data required"
            }), 400
        
        step_type = data.get('step_type')
        inputs = data.get('inputs', {})
        
        core = get_multimodal_core()
        
        if step_type == "image_analysis":
            result = core.process_image(inputs.get('image_path'), task="analyze")
        elif step_type == "image_generation":
            result = core.generate_content(
                inputs.get('prompt'), 
                content_type="image", 
                style=inputs.get('style', 'text_card')
            )
        elif step_type == "video_creation":
            result = core.generate_content(
                inputs.get('content'),
                content_type="video",
                style=inputs.get('type', 'slideshow')
            )
        elif step_type == "image_enhancement":
            result = core.process_image(inputs.get('image_path'), task="enhance")
        else:
            return jsonify({
                "success": False,
                "error": f"Unknown step type: {step_type}"
            }), 400
        
        return jsonify({
            "success": True,
            "step_type": step_type,
            "result": result,
            "workflow_output": {
                "generated_content": result.get("filepath") or result.get("url"),
                "content_type": "image" if "image" in step_type else "video",
                "metadata": result
            }
        })
        
    except Exception as e:
        logger.error(f"Workflow processing failed: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === PLUGIN INTEGRATION ===

@multimodal_bp.route('/plugins/status', methods=['GET'])
def get_plugin_status():
    """Get status of AI enhancement plugins"""
    try:
        core = get_multimodal_core()
        
        return jsonify({
            "success": True,
            "plugins": core.processor.available_plugins,
            "enhancement_available": any(core.processor.available_plugins.values()),
            "recommendations": {
                "for_advanced_image_analysis": "Configure OpenAI Vision API",
                "for_professional_image_generation": "Configure DALL-E API", 
                "for_ai_video_creation": "Configure Synthesia or HeyGen API",
                "local_capabilities": "Always available as fallback"
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting plugin status: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# === TEMPLATES & EXAMPLES ===

@multimodal_bp.route('/templates', methods=['GET'])
def get_workflow_templates():
    """Get multi-modal workflow templates"""
    templates = {
        "content_creation": {
            "name": "AI Content Creation Pipeline",
            "description": "Generate image and video content from text",
            "steps": [
                {"type": "image_generation", "input": "text_prompt"},
                {"type": "video_creation", "input": "generated_image"},
                {"type": "enhancement", "input": "generated_video"}
            ]
        },
        "image_processing": {
            "name": "Image Analysis & Enhancement",
            "description": "Analyze and enhance uploaded images",
            "steps": [
                {"type": "image_upload", "input": "user_file"},
                {"type": "image_analysis", "input": "uploaded_image"},
                {"type": "image_enhancement", "input": "analyzed_image"}
            ]
        },
        "social_media": {
            "name": "Social Media Content Generator",
            "description": "Create social media posts with images",
            "steps": [
                {"type": "text_generation", "input": "topic"},
                {"type": "image_generation", "input": "generated_text"},
                {"type": "quote_card", "input": "text_and_image"}
            ]
        }
    }
    
    return jsonify({
        "success": True,
        "templates": templates
    })

# === ERROR HANDLERS ===

@multimodal_bp.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "success": False,
        "error": f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)}MB"
    }), 413

@multimodal_bp.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Multi-modal endpoint not found"
    }), 404

@multimodal_bp.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Internal multi-modal processing error"
    }), 500

# Register with main app
def register_multimodal_routes(app):
    """Register Multi-Modal routes with Flask app"""
    app.register_blueprint(multimodal_bp)
    logger.info("✅ Multi-Modal routes registered")
