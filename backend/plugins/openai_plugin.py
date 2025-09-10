# === openai_plugin.py ===
# 📁 Location: backend/plugins/
# 🔍 Purpose: OpenAI integration for chat, code generation, and tools
# =====================================================

"""
CAT CHAT OpenAI Plugin
Handles all OpenAI-based tasks including:
- Chat conversations
- Code generation
- Tool usage
- Fallback when Claude unavailable
"""

import os
import json
import logging
from typing import Dict, Any, Optional, List
import openai
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

class OpenAIPlugin:
    """OpenAI API integration plugin"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        
        # Initialize OpenAI client (new API)
        if self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
                self.openai_available = True
            except ImportError:
                logger.error("OpenAI package not available - please install: pip install openai")
                self.openai_available = False
        else:
            self.openai_available = False
        
        self.memory_manager = None
        self.load_memory_manager()
        
        # Default configurations
        self.default_model = "gpt-4o-mini"  # More cost-effective default
        self.code_model = "gpt-4o"
        self.max_tokens = 2048
        self.temperature = 0.7
        
        logger.info(f"OpenAI Plugin initialized - Available: {self.openai_available}")
    
    def load_memory_manager(self):
        """Load memory manager if available"""
        try:
            from memory_manager import MemoryManager
            self.memory_manager = MemoryManager()
        except ImportError:
            logger.warning("Memory manager not available")
    
    def process(self, task_type: str, payload: Dict) -> Dict:
        """Main processing entry point"""
        if not self.openai_available:
            return {
                "error": "no_api_key",
                "message": "OpenAI API key not configured. Please add OPENAI_API_KEY to your environment."
            }
        
        # Route based on task type
        if task_type == "chat":
            return self.handle_chat(payload)
        elif task_type == "code":
            return self.handle_code(payload)
        elif task_type == "fallback":
            return self.handle_fallback(payload)
        elif task_type == "tools":
            return self.handle_tools(payload)
        elif task_type == "summarize":
            return self.handle_summarize(payload)
        else:
            return self.handle_general(payload)
    
    def handle_chat(self, payload: Dict) -> Dict:
        """Handle chat conversation"""
        try:
            prompt = payload.get('prompt', '')
            if not prompt:
                return {"error": "No prompt provided"}
            
            # Apply memory if requested
            if payload.get('use_memory', False):
                prompt = self._inject_memory(prompt, payload)
            
            # Apply persona and tone
            messages = self._build_messages(prompt, payload)
            
            # Get model settings
            model = payload.get('model', self.default_model)
            temperature = payload.get('temperature', self.temperature)
            max_tokens = payload.get('max_tokens', self.max_tokens)
            
            # Call OpenAI API (new client)
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            reply = response.choices[0].message.content
            
            # Save to memory if enabled
            if payload.get('save_to_memory', True) and self.memory_manager:
                self._save_to_memory('chat', prompt, reply, payload)
            
            return {
                "status": "success",
                "reply": reply,
                "model": model,
                "used_memory": payload.get('use_memory', False)
            }
            
        except Exception as e:
            logger.error(f"Chat handling error: {e}")
            return {"error": str(e)}
    
    def handle_code(self, payload: Dict) -> Dict:
        """Handle code generation"""
        try:
            prompt = payload.get('prompt', '')
            if not prompt:
                return {"error": "No coding prompt provided"}
            
            # Add code generation instructions
            system_prompt = """You are an expert programmer. Generate complete, working code.
            Include proper error handling and documentation.
            Make the code production-ready and efficient."""
            
            # Apply memory if requested
            if payload.get('use_memory', False):
                prompt = self._inject_memory(prompt, payload)
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
            
            # Use code model with lower temperature for accuracy
            response = self.client.chat.completions.create(
                model=self.code_model,
                messages=messages,
                temperature=0.2,
                max_tokens=payload.get('max_tokens', 4096)
            )
            
            code_output = response.choices[0].message.content
            
            # Save code to file if requested
            if payload.get('save_to_file', True):
                filename = self._save_code_to_file(code_output, payload)
            else:
                filename = None
            
            # Upload to Drive if path provided
            if payload.get('path'):
                self._upload_to_drive(code_output, filename, payload)
            
            return {
                "status": "success",
                "code": code_output,
                "file": filename,
                "model": self.code_model,
                "preview": code_output[:500] + "..." if len(code_output) > 500 else code_output
            }
            
        except Exception as e:
            logger.error(f"Code generation error: {e}")
            return {"error": str(e)}
    
    def handle_fallback(self, payload: Dict) -> Dict:
        """Handle fallback requests when Claude unavailable"""
        try:
            # Use GPT-4o for fallback with adjusted prompting
            prompt = payload.get('prompt', '')
            
            # Add fallback context
            system_prompt = """You are a helpful AI assistant providing a fallback response.
            Be comprehensive and thoughtful in your response."""
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
            
            response = self.client.chat.completions.create(
                model=self.default_model,
                messages=messages,
                temperature=0.7,
                max_tokens=payload.get('max_tokens', 1024)
            )
            
            return {
                "status": "fallback",
                "reply": response.choices[0].message.content,
                "model": self.default_model,
                "note": "Response generated via OpenAI fallback"
            }
            
        except Exception as e:
            logger.error(f"Fallback error: {e}")
            return {"error": f"Fallback failed: {str(e)}"}
    
    def handle_tools(self, payload: Dict) -> Dict:
        """Handle tool/function calling requests"""
        try:
            prompt = payload.get('prompt', '')
            tools = payload.get('tools', [])
            
            if not tools:
                # Default tools if none specified
                tools = [
                    {
                        "type": "function",
                        "function": {
                            "name": "search_memory",
                            "description": "Search through stored memories",
                            "parameters": {
                                "type": "object",
                                "properties": {
                                    "query": {"type": "string"},
                                    "limit": {"type": "integer"}
                                }
                            }
                        }
                    }
                ]
            
            messages = [
                {"role": "user", "content": prompt}
            ]
            
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                tools=tools,
                tool_choice="auto"
            )
            
            return {
                "status": "success",
                "response": response.choices[0].message,
                "model": "gpt-4o"
            }
            
        except Exception as e:
            logger.error(f"Tools error: {e}")
            return {"error": str(e)}
    
    def handle_summarize(self, payload: Dict) -> Dict:
        """Handle text summarization"""
        try:
            text = payload.get('text', '')
            if not text:
                return {"error": "No text to summarize"}
            
            prompt = f"Please provide a concise summary of the following text:\n\n{text}"
            
            response = self.client.chat.completions.create(
                model=self.default_model,
                messages=[
                    {"role": "system", "content": "You are a summarization expert. Provide clear, concise summaries."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            return {
                "status": "success",
                "summary": response.choices[0].message.content,
                "model": self.default_model
            }
            
        except Exception as e:
            logger.error(f"Summarization error: {e}")
            return {"error": str(e)}
    
    def handle_general(self, payload: Dict) -> Dict:
        """Handle general requests"""
        # Default to chat handling
        return self.handle_chat(payload)
    
    def _inject_memory(self, prompt: str, payload: Dict) -> str:
        """Inject memory context into prompt"""
        if not self.memory_manager:
            return prompt
        
        try:
            scope = payload.get('memory_scope', 'latest')
            memory_entries = []
            
            if scope == 'latest':
                memory_entries = self.memory_manager.get_entries(limit=5)
            elif scope == 'week':
                # Get entries from last week
                from datetime import datetime, timedelta
                week_ago = datetime.now() - timedelta(days=7)
                memory_entries = self.memory_manager.get_entries(
                    filter_func=lambda e: datetime.fromisoformat(e.get('created_at', '')) > week_ago,
                    limit=20
                )
            elif isinstance(scope, int):
                memory_entries = self.memory_manager.get_entries(limit=scope)
            
            if memory_entries:
                memory_context = "\n".join([
                    f"[{e.get('created_at', '')}] {e.get('type', '')}: {e.get('content', '')}"
                    for e in memory_entries
                ])
                prompt = f"[Memory Context]\n{memory_context}\n\n[Current Request]\n{prompt}"
            
        except Exception as e:
            logger.error(f"Memory injection error: {e}")
        
        return prompt
    
    def _build_messages(self, prompt: str, payload: Dict) -> List[Dict]:
        """Build messages array with persona and tone"""
        messages = []
        
        # Get persona settings
        tone = payload.get('tone', 'directive')
        fluff_level = payload.get('fluff_level', 1)
        filter_level = payload.get('filter_level', 'pg')
        emoji_bank = payload.get('emoji_bank', [])
        
        # Build system prompt based on settings
        system_parts = []
        
        # [CLAUDE ENHANCEMENT] - Language and cultural context for OpenAI
        language_context = payload.get('language_context', {})
        if language_context:
            user_language = language_context.get('user_language', 'en')
            language_name = language_context.get('language_name', 'English')
            cultural_context = language_context.get('cultural_context', {})
            region = cultural_context.get('region', 'US')
            formality = cultural_context.get('formality', 'neutral')
            rtl = cultural_context.get('rtl', False)
            
            if user_language != 'en':
                system_parts.append(f"Respond in {language_name} ({user_language}) unless specifically asked for English.")
                system_parts.append(f"Adapt your communication style to be culturally appropriate for {region}.")
                
                if formality == 'formal':
                    system_parts.append("Use formal language and respectful tone.")
                elif formality == 'polite':
                    system_parts.append("Use polite, courteous language with appropriate honorifics.")
                elif formality == 'casual':
                    system_parts.append("You can use casual, friendly language.")
                else:
                    system_parts.append("Use professional but approachable tone.")
                
                if rtl:
                    system_parts.append("Remember this is a right-to-left language context.")
                
                system_parts.append("For technical terms, you may use English terms but explain them in the user's language.")
        
        # Tone instructions
        tone_map = {
            'directive': "Be direct, concise, and action-oriented.",
            'whimsical': "Be creative, playful, and imaginative.",
            'motivational': "Be encouraging, energetic, and inspiring.",
            'chill': "Be relaxed, casual, and friendly.",
            'direct': "Be straightforward and to the point.",
            'aggressive': "Be bold, assertive, and uncompromising."
        }
        system_parts.append(tone_map.get(tone, "Be helpful and professional."))
        
        # Fluff level
        if fluff_level == 0:
            system_parts.append("Avoid any unnecessary elaboration. Be extremely concise.")
        elif fluff_level == 1:
            system_parts.append("Keep responses focused and efficient.")
        elif fluff_level == 2:
            system_parts.append("Add some personality and context to responses.")
        elif fluff_level >= 3:
            system_parts.append("Be expressive and elaborate in responses.")
        
        # Filter level
        if filter_level == 'off':
            system_parts.append("No content filtering required.")
        elif filter_level == 'teen':
            system_parts.append("Keep content appropriate for teenagers.")
        else:  # pg
            system_parts.append("Keep content family-friendly.")
        
        # Emoji usage
        if emoji_bank:
            emoji_str = ' '.join(emoji_bank[:3])
            system_parts.append(f"Use these emojis occasionally: {emoji_str}")
        
        system_prompt = " ".join(system_parts)
        messages.append({"role": "system", "content": system_prompt})
        
        # Add conversation history if present
        if payload.get('history'):
            for msg in payload['history']:
                messages.append(msg)
        
        # Add current prompt
        messages.append({"role": "user", "content": prompt})
        
        return messages
    
    def _save_to_memory(self, entry_type: str, prompt: str, response: str, payload: Dict):
        """Save interaction to memory"""
        if not self.memory_manager:
            return
        
        try:
            entry = {
                'type': entry_type,
                'prompt': prompt,
                'response': response,
                'persona': payload.get('persona', 'default'),
                'model': payload.get('model', self.default_model),
                'metadata': {
                    'tone': payload.get('tone'),
                    'fluff_level': payload.get('fluff_level'),
                    'used_memory': payload.get('use_memory', False)
                }
            }
            
            self.memory_manager.add_entry(entry)
            
        except Exception as e:
            logger.error(f"Failed to save to memory: {e}")
    
    def _save_code_to_file(self, code: str, payload: Dict) -> str:
        """Save generated code to file"""
        try:
            output_dir = Path('output')
            output_dir.mkdir(exist_ok=True)
            
            # Determine file extension
            language = payload.get('language', 'python')
            ext_map = {
                'python': '.py',
                'javascript': '.js',
                'typescript': '.ts',
                'java': '.java',
                'cpp': '.cpp',
                'c': '.c',
                'html': '.html',
                'css': '.css'
            }
            extension = ext_map.get(language, '.txt')
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"code_{timestamp}{extension}"
            filepath = output_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            
            logger.info(f"Saved code to {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Failed to save code: {e}")
            return None
    
    def _upload_to_drive(self, content: str, filename: str, payload: Dict):
        """Upload generated content to Google Drive"""
        try:
            import requests
            
            upload_data = {
                'filename': filename or 'generated_code.txt',
                'data': content,
                'mime': 'text/plain',
                'path': payload['path'],
                'access_tokens': payload.get('access_token', '')
            }
            
            response = requests.post(
                'http://localhost:8080/upload-drive',
                json=upload_data
            )
            
            if response.status_code == 200:
                logger.info("Uploaded to Drive successfully")
            else:
                logger.error(f"Drive upload failed: {response.text}")
                
        except Exception as e:
            logger.error(f"Drive upload error: {e}")

# Plugin metadata
__version__ = "1.0.0"
__description__ = "OpenAI integration for chat, code, and tools"
__author__ = "CAT CHAT Team"
__requirements__ = ["openai"]
