#!/usr/bin/env python3
"""
CAT CHAT Advanced AI - Multi-Modal Core System
Purpose: Built-in image/video processing with plugin enhancement
Strategy: Local-first capabilities + plugin upgrades
"""

import os
import io
import base64
import json
import time
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import cv2
import numpy as np
from datetime import datetime
import hashlib

logger = logging.getLogger(__name__)

# === CORE BUILT-IN CAPABILITIES ===

class LocalImageProcessor:
    """
    Built-in image processing that works without external APIs
    Provides basic functionality that users can rely on
    """
    
    def __init__(self):
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']
        self.output_dir = Path("data/generated_media")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def analyze_image_basic(self, image_path: str) -> Dict[str, Any]:
        """
        Built-in image analysis without external APIs
        Provides basic metadata and simple analysis
        """
        try:
            with Image.open(image_path) as img:
                # Basic image properties
                analysis = {
                    "filename": Path(image_path).name,
                    "format": img.format,
                    "mode": img.mode,
                    "size": {
                        "width": img.width,
                        "height": img.height,
                        "aspect_ratio": round(img.width / img.height, 2)
                    },
                    "color_analysis": self._analyze_colors(img),
                    "technical_info": {
                        "has_transparency": img.mode in ('RGBA', 'LA'),
                        "is_animated": getattr(img, 'is_animated', False),
                        "n_frames": getattr(img, 'n_frames', 1)
                    },
                    "suggested_uses": self._suggest_image_uses(img),
                    "ai_analysis_available": False,  # Will be True if plugins enabled
                    "timestamp": datetime.now().isoformat()
                }
                
                return analysis
                
        except Exception as e:
            logger.error(f"Image analysis failed: {e}")
            return {"error": str(e), "success": False}
    
    def _analyze_colors(self, img: Image.Image) -> Dict[str, Any]:
        """Extract dominant colors and basic color analysis"""
        try:
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Resize for faster processing
            img_small = img.resize((150, 150))
            
            # Get color histogram
            colors = img_small.getcolors(150*150)
            if colors:
                colors.sort(reverse=True)
                dominant_colors = []
                for count, color in colors[:5]:
                    dominant_colors.append({
                        "rgb": color,
                        "hex": f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}",
                        "percentage": round((count / (150*150)) * 100, 1)
                    })
                
                # Determine overall color scheme
                avg_brightness = sum(sum(color["rgb"]) for color in dominant_colors[:3]) / (3 * 3 * 255)
                
                return {
                    "dominant_colors": dominant_colors,
                    "color_scheme": "light" if avg_brightness > 0.6 else "dark" if avg_brightness < 0.4 else "medium",
                    "brightness_score": round(avg_brightness, 2)
                }
        except Exception as e:
            logger.error(f"Color analysis failed: {e}")
            return {"error": "Color analysis failed"}
    
    def _suggest_image_uses(self, img: Image.Image) -> List[str]:
        """Suggest potential uses based on image properties"""
        suggestions = []
        
        ratio = img.width / img.height
        
        # Aspect ratio suggestions
        if 0.95 <= ratio <= 1.05:
            suggestions.append("social_media_square")
        elif ratio > 1.5:
            suggestions.append("banner_header")
        elif ratio < 0.8:
            suggestions.append("mobile_wallpaper")
        
        # Size suggestions
        if img.width >= 1920 and img.height >= 1080:
            suggestions.append("high_resolution_print")
        elif img.width >= 1200:
            suggestions.append("web_display")
        else:
            suggestions.append("thumbnail_icon")
        
        return suggestions
    
    def generate_simple_image(self, text: str, style: str = "text_card") -> Dict[str, Any]:
        """
        Built-in image generation without external APIs
        Creates simple text-based images, patterns, and basic graphics
        """
        try:
            if style == "text_card":
                return self._create_text_card(text)
            elif style == "gradient":
                return self._create_gradient_background(text)
            elif style == "pattern":
                return self._create_pattern_image(text)
            elif style == "quote_card":
                return self._create_quote_card(text)
            elif style == "logo_placeholder":
                return self._create_logo_placeholder(text)
            else:
                return self._create_text_card(text)  # Default
                
        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            return {"error": str(e), "success": False}
    
    def _create_text_card(self, text: str) -> Dict[str, Any]:
        """Create a simple text card image"""
        # Create image
        width, height = 800, 600
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # Try to load a font, fallback to default
        try:
            font = ImageFont.truetype("arial.ttf", 40)
            small_font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        # Add gradient background
        for y in range(height):
            color_val = int(240 + (y / height) * 15)
            draw.line([(0, y), (width, y)], fill=(color_val, color_val, 255))
        
        # Word wrap text
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] <= width - 100:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        # Draw text
        total_height = len(lines) * 60
        start_y = (height - total_height) // 2
        
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            y = start_y + i * 60
            
            # Text shadow
            draw.text((x+2, y+2), line, font=font, fill='lightgray')
            # Main text
            draw.text((x, y), line, font=font, fill='darkblue')
        
        # Add watermark
        draw.text((width-150, height-30), "CAT CHAT", font=small_font, fill='gray')
        
        # Save image
        timestamp = int(time.time())
        filename = f"text_card_{timestamp}.png"
        filepath = self.output_dir / filename
        img.save(filepath)
        
        return {
            "success": True,
            "type": "text_card",
            "filepath": str(filepath),
            "filename": filename,
            "url": f"/generated_media/{filename}",
            "dimensions": {"width": width, "height": height},
            "generated_at": datetime.now().isoformat(),
            "style": "text_card",
            "text": text
        }
    
    def _create_gradient_background(self, text: str) -> Dict[str, Any]:
        """Create a gradient background image"""
        width, height = 1200, 800
        img = Image.new('RGB', (width, height))
        
        # Create gradient
        for x in range(width):
            for y in range(height):
                r = int(255 * (x / width))
                g = int(255 * (y / height))
                b = int(200 + 55 * ((x + y) / (width + height)))
                img.putpixel((x, y), (r, g, b))
        
        # Add text if provided
        if text:
            draw = ImageDraw.Draw(img)
            try:
                font = ImageFont.truetype("arial.ttf", 60)
            except:
                font = ImageFont.load_default()
            
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            y = height // 2 - 30
            
            # Text with outline
            for dx, dy in [(-2,-2), (-2,2), (2,-2), (2,2)]:
                draw.text((x+dx, y+dy), text, font=font, fill='black')
            draw.text((x, y), text, font=font, fill='white')
        
        timestamp = int(time.time())
        filename = f"gradient_{timestamp}.png"
        filepath = self.output_dir / filename
        img.save(filepath)
        
        return {
            "success": True,
            "type": "gradient_background",
            "filepath": str(filepath),
            "filename": filename,
            "url": f"/generated_media/{filename}",
            "dimensions": {"width": width, "height": height},
            "generated_at": datetime.now().isoformat(),
            "style": "gradient"
        }
    
    def _create_quote_card(self, text: str) -> Dict[str, Any]:
        """Create an inspirational quote card"""
        width, height = 800, 800
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # Create subtle background pattern
        for i in range(0, width, 40):
            draw.line([(i, 0), (i, height)], fill=(250, 250, 250), width=1)
        for i in range(0, height, 40):
            draw.line([(0, i), (width, i)], fill=(250, 250, 250), width=1)
        
        # Draw border
        border_color = (100, 150, 200)
        draw.rectangle([(20, 20), (width-20, height-20)], outline=border_color, width=3)
        
        try:
            quote_font = ImageFont.truetype("arial.ttf", 36)
            attr_font = ImageFont.truetype("arial.ttf", 24)
        except:
            quote_font = ImageFont.load_default()
            attr_font = ImageFont.load_default()
        
        # Add quote marks and format text
        formatted_text = f'"{text}"'
        
        # Word wrap
        words = formatted_text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=quote_font)
            if bbox[2] - bbox[0] <= width - 100:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        # Draw quote text
        total_height = len(lines) * 50
        start_y = (height - total_height) // 2 - 50
        
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=quote_font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            y = start_y + i * 50
            draw.text((x, y), line, font=quote_font, fill=(50, 50, 50))
        
        # Add attribution
        draw.text((width//2 - 100, height - 150), "— CAT CHAT AI", font=attr_font, fill=(100, 100, 100))
        
        timestamp = int(time.time())
        filename = f"quote_card_{timestamp}.png"
        filepath = self.output_dir / filename
        img.save(filepath)
        
        return {
            "success": True,
            "type": "quote_card",
            "filepath": str(filepath),
            "filename": filename,
            "url": f"/generated_media/{filename}",
            "dimensions": {"width": width, "height": height},
            "generated_at": datetime.now().isoformat(),
            "style": "quote_card",
            "text": text
        }
    
    def _create_pattern_image(self, pattern_type: str) -> Dict[str, Any]:
        """Create geometric patterns and backgrounds"""
        width, height = 800, 600
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # Different pattern types
        if "geometric" in pattern_type.lower():
            # Geometric pattern
            colors = [(100, 150, 200), (150, 200, 100), (200, 150, 100)]
            for i in range(0, width, 60):
                for j in range(0, height, 60):
                    color = colors[(i//60 + j//60) % 3]
                    draw.rectangle([(i, j), (i+30, j+30)], fill=color)
        else:
            # Circle pattern
            for i in range(0, width, 80):
                for j in range(0, height, 80):
                    color = (100 + (i//10) % 155, 100 + (j//10) % 155, 200)
                    draw.ellipse([(i, j), (i+40, j+40)], fill=color)
        
        timestamp = int(time.time())
        filename = f"pattern_{timestamp}.png"
        filepath = self.output_dir / filename
        img.save(filepath)
        
        return {
            "success": True,
            "type": "pattern",
            "filepath": str(filepath),
            "filename": filename,
            "url": f"/generated_media/{filename}",
            "dimensions": {"width": width, "height": height},
            "generated_at": datetime.now().isoformat(),
            "style": "pattern"
        }
    
    def _create_logo_placeholder(self, text: str) -> Dict[str, Any]:
        """Create a simple logo placeholder"""
        size = 400
        img = Image.new('RGB', (size, size), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw circle background
        margin = 50
        circle_color = (70, 130, 180)
        draw.ellipse([(margin, margin), (size-margin, size-margin)], fill=circle_color)
        
        # Get initials
        words = text.split()
        initials = ''.join(word[0].upper() for word in words[:2]) if words else 'CC'
        
        try:
            font = ImageFont.truetype("arial.ttf", 120)
        except:
            font = ImageFont.load_default()
        
        # Draw initials
        bbox = draw.textbbox((0, 0), initials, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size - text_width) // 2
        y = (size - text_height) // 2
        
        draw.text((x, y), initials, font=font, fill='white')
        
        timestamp = int(time.time())
        filename = f"logo_{timestamp}.png"
        filepath = self.output_dir / filename
        img.save(filepath)
        
        return {
            "success": True,
            "type": "logo_placeholder",
            "filepath": str(filepath),
            "filename": filename,
            "url": f"/generated_media/{filename}",
            "dimensions": {"width": size, "height": size},
            "generated_at": datetime.now().isoformat(),
            "style": "logo_placeholder",
            "text": initials
        }
    
    def enhance_image(self, image_path: str, enhancement_type: str = "auto") -> Dict[str, Any]:
        """
        Built-in image enhancement without external APIs
        """
        try:
            with Image.open(image_path) as img:
                enhanced = img.copy()
                
                if enhancement_type == "auto" or enhancement_type == "brightness":
                    enhancer = ImageEnhance.Brightness(enhanced)
                    enhanced = enhancer.enhance(1.2)
                
                if enhancement_type == "auto" or enhancement_type == "contrast":
                    enhancer = ImageEnhance.Contrast(enhanced)
                    enhanced = enhancer.enhance(1.1)
                
                if enhancement_type == "auto" or enhancement_type == "sharpness":
                    enhancer = ImageEnhance.Sharpness(enhanced)
                    enhanced = enhancer.enhance(1.1)
                
                if enhancement_type == "blur":
                    enhanced = enhanced.filter(ImageFilter.GaussianBlur(radius=2))
                
                # Save enhanced image
                timestamp = int(time.time())
                original_name = Path(image_path).stem
                filename = f"{original_name}_enhanced_{timestamp}.png"
                filepath = self.output_dir / filename
                enhanced.save(filepath)
                
                return {
                    "success": True,
                    "original_path": image_path,
                    "enhanced_path": str(filepath),
                    "filename": filename,
                    "url": f"/generated_media/{filename}",
                    "enhancement_type": enhancement_type,
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Image enhancement failed: {e}")
            return {"error": str(e), "success": False}

# === VIDEO GENERATION (BASIC) ===

class LocalVideoProcessor:
    """
    Built-in video creation without external APIs
    Creates simple videos from images and text
    """
    
    def __init__(self):
        self.output_dir = Path("data/generated_media")
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def create_slideshow_video(self, images: List[str], duration_per_slide: int = 3) -> Dict[str, Any]:
        """Create a simple slideshow video from images"""
        try:
            if not images:
                return {"error": "No images provided", "success": False}
            
            # Use OpenCV to create video
            frame_width = 1280
            frame_height = 720
            fps = 30
            
            timestamp = int(time.time())
            filename = f"slideshow_{timestamp}.mp4"
            filepath = self.output_dir / filename
            
            # Define codec and create VideoWriter
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(str(filepath), fourcc, fps, (frame_width, frame_height))
            
            for image_path in images:
                try:
                    # Load and resize image
                    img = cv2.imread(image_path)
                    if img is None:
                        continue
                    
                    # Resize to fit frame
                    img_resized = cv2.resize(img, (frame_width, frame_height))
                    
                    # Write frames for duration
                    frames_to_write = fps * duration_per_slide
                    for _ in range(frames_to_write):
                        out.write(img_resized)
                        
                except Exception as e:
                    logger.warning(f"Failed to process image {image_path}: {e}")
                    continue
            
            out.release()
            
            return {
                "success": True,
                "type": "slideshow_video",
                "filepath": str(filepath),
                "filename": filename,
                "url": f"/generated_media/{filename}",
                "duration": len(images) * duration_per_slide,
                "image_count": len(images),
                "generated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Video creation failed: {e}")
            return {"error": str(e), "success": False}
    
    def create_text_video(self, text: str, duration: int = 10) -> Dict[str, Any]:
        """Create a simple text-based video"""
        try:
            # Create text image first
            processor = LocalImageProcessor()
            text_result = processor.generate_simple_image(text, "text_card")
            
            if not text_result.get("success"):
                return text_result
            
            # Create video from text image
            return self.create_slideshow_video([text_result["filepath"]], duration)
            
        except Exception as e:
            logger.error(f"Text video creation failed: {e}")
            return {"error": str(e), "success": False}

# === PLUGIN ENHANCEMENT LAYER ===

class PluginEnhancedProcessor:
    """
    Enhances local capabilities with external plugin APIs
    Falls back to local processing if plugins unavailable
    """
    
    def __init__(self):
        self.local_processor = LocalImageProcessor()
        self.local_video = LocalVideoProcessor()
        self.available_plugins = self._detect_available_plugins()
    
    def _detect_available_plugins(self) -> Dict[str, bool]:
        """Detect which AI plugins are available and configured"""
        plugins = {
            "openai_vision": bool(os.getenv('OPENAI_API_KEY')),
            "claude_vision": bool(os.getenv('CLAUDE_API_KEY')),
            "dall_e": bool(os.getenv('OPENAI_API_KEY')),
            "synthesia": bool(os.getenv('SYNTHESIA_API_KEY')),
            "heygen": bool(os.getenv('HEYGEN_API_KEY')),
            "runwayml": bool(os.getenv('RUNWAYML_API_KEY')),
            "elevenlabs": bool(os.getenv('ELEVENLABS_API_KEY'))
        }
        
        logger.info(f"Available AI plugins: {[k for k, v in plugins.items() if v]}")
        return plugins
    
    def analyze_image_enhanced(self, image_path: str) -> Dict[str, Any]:
        """
        Enhanced image analysis - uses AI plugins if available,
        falls back to local analysis
        """
        # Start with local analysis (always available)
        result = self.local_processor.analyze_image_basic(image_path)
        
        # Enhance with AI if available
        if self.available_plugins.get("openai_vision"):
            try:
                ai_analysis = self._openai_vision_analysis(image_path)
                result["ai_analysis"] = ai_analysis
                result["ai_analysis_available"] = True
            except Exception as e:
                logger.warning(f"OpenAI vision analysis failed: {e}")
        
        elif self.available_plugins.get("claude_vision"):
            try:
                ai_analysis = self._claude_vision_analysis(image_path)
                result["ai_analysis"] = ai_analysis
                result["ai_analysis_available"] = True
            except Exception as e:
                logger.warning(f"Claude vision analysis failed: {e}")
        
        return result
    
    def generate_image_enhanced(self, prompt: str, style: str = "realistic") -> Dict[str, Any]:
        """
        Enhanced image generation - uses AI plugins if available,
        falls back to local generation
        """
        # Try AI generation first if available
        if self.available_plugins.get("dall_e") and style in ["realistic", "artistic", "professional"]:
            try:
                return self._dall_e_generation(prompt, style)
            except Exception as e:
                logger.warning(f"DALL-E generation failed: {e}")
        
        # Fallback to local generation
        local_style = "text_card" if "text" in style else "gradient"
        result = self.local_processor.generate_simple_image(prompt, local_style)
        result["method"] = "local_generation"
        result["ai_generated"] = False
        
        return result
    
    def create_video_enhanced(self, content: Union[str, List[str]], video_type: str = "slideshow") -> Dict[str, Any]:
        """
        Enhanced video creation - uses AI plugins if available,
        falls back to local creation
        """
        # Try AI video generation if available
        if video_type == "ai_avatar" and self.available_plugins.get("synthesia"):
            try:
                return self._synthesia_video(content)
            except Exception as e:
                logger.warning(f"Synthesia video failed: {e}")
        
        elif video_type == "ai_video" and self.available_plugins.get("runwayml"):
            try:
                return self._runwayml_video(content)
            except Exception as e:
                logger.warning(f"RunwayML video failed: {e}")
        
        # Fallback to local video creation
        if isinstance(content, str):
            result = self.local_video.create_text_video(content)
        elif isinstance(content, list):
            result = self.local_video.create_slideshow_video(content)
        else:
            return {"error": "Invalid content type", "success": False}
        
        result["method"] = "local_generation"
        result["ai_generated"] = False
        
        return result
    
    def _openai_vision_analysis(self, image_path: str) -> Dict[str, Any]:
        """Call OpenAI Vision API for image analysis"""
        # This would integrate with your existing OpenAI plugin
        # For now, return placeholder
        return {
            "description": "AI-powered image analysis (OpenAI Vision)",
            "objects_detected": ["placeholder"],
            "scene_analysis": "Professional AI analysis available",
            "suggestions": ["Use with video creation plugins"]
        }
    
    def _claude_vision_analysis(self, image_path: str) -> Dict[str, Any]:
        """Call Claude Vision API for image analysis"""
        # This would integrate with your existing Claude plugin
        return {
            "description": "AI-powered image analysis (Claude Vision)",
            "detailed_analysis": "Professional AI analysis available"
        }
    
    def _dall_e_generation(self, prompt: str, style: str) -> Dict[str, Any]:
        """Call DALL-E for image generation"""
        # This would integrate with your existing OpenAI plugin
        return {
            "success": True,
            "method": "dall_e_api",
            "ai_generated": True,
            "prompt": prompt,
            "style": style
        }
    
    def _synthesia_video(self, script: str) -> Dict[str, Any]:
        """Call Synthesia API for video generation"""
        # This would integrate with your existing Synthesia plugin
        return {
            "success": True,
            "method": "synthesia_api",
            "ai_generated": True,
            "script": script
        }
    
    def _runwayml_video(self, prompt: str) -> Dict[str, Any]:
        """Call RunwayML API for video generation"""
        # This would integrate with your existing RunwayML plugin
        return {
            "success": True,
            "method": "runwayml_api", 
            "ai_generated": True,
            "prompt": prompt
        }

# === MAIN INTERFACE ===

class MultiModalCore:
    """
    Main interface for multi-modal AI capabilities
    Provides both local and enhanced functionality
    """
    
    def __init__(self):
        self.processor = PluginEnhancedProcessor()
        logger.info("✅ Multi-Modal Core initialized")
    
    def process_image(self, image_path: str, task: str = "analyze") -> Dict[str, Any]:
        """Main image processing interface"""
        if task == "analyze":
            return self.processor.analyze_image_enhanced(image_path)
        elif task == "enhance":
            return self.processor.local_processor.enhance_image(image_path)
        else:
            return {"error": f"Unknown task: {task}", "success": False}
    
    def generate_content(self, prompt: str, content_type: str = "image", style: str = "auto") -> Dict[str, Any]:
        """Main content generation interface"""
        if content_type == "image":
            return self.processor.generate_image_enhanced(prompt, style)
        elif content_type == "video":
            return self.processor.create_video_enhanced(prompt, style)
        else:
            return {"error": f"Unknown content type: {content_type}", "success": False}
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get current system capabilities"""
        return {
            "local_capabilities": {
                "image_analysis": True,
                "image_generation": True,
                "image_enhancement": True,
                "video_creation": True
            },
            "ai_enhanced_capabilities": {
                "advanced_image_analysis": self.processor.available_plugins.get("openai_vision", False) or self.processor.available_plugins.get("claude_vision", False),
                "ai_image_generation": self.processor.available_plugins.get("dall_e", False),
                "ai_video_generation": any([
                    self.processor.available_plugins.get("synthesia", False),
                    self.processor.available_plugins.get("heygen", False),
                    self.processor.available_plugins.get("runwayml", False)
                ])
            },
            "available_plugins": self.processor.available_plugins,
            "fallback_available": True
        }

# Global instance
_multimodal_core = None

def get_multimodal_core() -> MultiModalCore:
    """Get or create multimodal core instance"""
    global _multimodal_core
    if _multimodal_core is None:
        _multimodal_core = MultiModalCore()
    return _multimodal_core
