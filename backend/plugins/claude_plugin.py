# === claude_plugin.py ===
# 📁 Location: backend/plugins/
# 🔍 Purpose: Claude integration for chat, longform content, and personas
# =====================================================

"""
CAT CHAT Claude Plugin
Handles Claude-based tasks including:
- Chat conversations with personality
- Long-form content generation
- Persona-driven interactions
- Complex reasoning tasks
"""

import os
import json
import logging
import requests
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

class ClaudePlugin:
    """Claude API integration plugin"""
    
    def __init__(self):
        self.api_key = os.getenv("CLAUDE_API_KEY")
        self.api_url = "https://api.anthropic.com/v1/messages"
        
        self.memory_manager = None
        self.load_memory_manager()
        
        # Default configurations
        self.default_model = "claude-3-sonnet-20240229"
        self.max_tokens = 4096
        self.temperature = 0.7
        
        logger.info("Claude Plugin initialized")
    
    def load_memory_manager(self):
        """Load memory manager if available"""
        try:
            from memory_manager import MemoryManager
            self.memory_manager = MemoryManager()
        except ImportError:
            logger.warning("Memory manager not available")
    
    def process(self, task_type: str, payload: Dict) -> Dict:
        """Main processing entry point"""
        if not self.api_key:
            return {
                "error": "no_api_key",
                "message": "Claude API key not configured. Please add your key."
            }
        
        # Route based on task type
        if task_type == "chat":
            return self.handle_chat(payload)
        elif task_type == "longform":
            return self.handle_longform(payload)
        elif task_type == "persona":
            return self.handle_persona_chat(payload)
        elif task_type == "reasoning":
            return self.handle_reasoning(payload)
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
            
            # Build messages with persona
            messages = self._build_messages(prompt, payload)
            
            # Prepare API request
            request_data = {
                "model": payload.get('model', self.default_model),
                "max_tokens": payload.get('max_tokens', self.max_tokens),
                "messages": messages,
                "temperature": payload.get('temperature', self.temperature)
            }
            
            # Add system prompt if needed
            system_prompt = self._build_system_prompt(payload)
            if system_prompt:
                request_data["system"] = system_prompt
            
            # Call Claude API
            response = requests.post(
                self.api_url,
                headers={
                    "x-api-key": self.api_key,
                    "content-type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json=request_data
            )
            
            if response.status_code != 200:
                return {"error": f"Claude API error: {response.status_code}", "details": response.text}
            
            result = response.json()
            reply = result['content'][0]['text'] if result.get('content') else ""
            
            # Save to memory if enabled
            if payload.get('save_to_memory', True) and self.memory_manager:
                self._save_to_memory('chat', prompt, reply, payload)
            
            return {
                "status": "success",
                "reply": reply,
                "model": request_data['model'],
                "used_memory": payload.get('use_memory', False)
            }
            
        except Exception as e:
            logger.error(f"Chat handling error: {e}")
            return {"error": str(e)}
    
    def handle_longform(self, payload: Dict) -> Dict:
        """Handle long-form content generation"""
        try:
            prompt = payload.get('prompt', '')
            content_type = payload.get('content_type', 'article')
            
            # Build specialized prompt for long-form
            system_prompt = f"""You are an expert {content_type} writer. 
            Create comprehensive, well-structured content with proper sections and formatting.
            Be thorough and detailed while maintaining engaging prose."""
            
            # Apply memory for context
            if payload.get('use_memory', False):
                prompt = self._inject_memory(prompt, payload)
            
            messages = [{"role": "user", "content": prompt}]
            
            request_data = {
                "model": self.default_model,
                "max_tokens": 4096,  # Max for long-form
                "messages": messages,
                "system": system_prompt,
                "temperature": 0.8  # More creative for long-form
            }
            
            response = requests.post(
                self.api_url,
                headers={
                    "x-api-key": self.api_key,
                    "content-type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json=request_data
            )
            
            if response.status_code != 200:
                return {"error": f"Claude API error: {response.status_code}"}
            
            result = response.json()
            content = result['content'][0]['text'] if result.get('content') else ""
            
            # Save to file if requested
            if payload.get('save_to_file', True):
                filename = self._save_content_to_file(content, content_type, payload)
            else:
                filename = None
            
            return {
                "status": "success",
                "content": content,
                "file": filename,
                "content_type": content_type,
                "length": len(content)
            }
            
        except Exception as e:
            logger.error(f"Long-form generation error: {e}")
            return {"error": str(e)}
    
    def handle_persona_chat(self, payload: Dict) -> Dict:
        """Handle persona-driven chat"""
        try:
            prompt = payload.get('prompt', '')
            persona_name = payload.get('persona', 'Daemon Girl')
            
            # Load persona data
            persona = self._load_persona(persona_name)
            if not persona:
                return {"error": f"Persona '{persona_name}' not found"}
            
            # Build persona-specific system prompt
            system_prompt = self._build_persona_prompt(persona)
            
            # Add example replies for consistency
            messages = []
            if persona.get('example_replies'):
                for example in persona['example_replies'][:2]:
                    messages.append({"role": "assistant", "content": example})
            
            messages.append({"role": "user", "content": prompt})
            
            request_data = {
                "model": self.default_model,
                "max_tokens": payload.get('max_tokens', 1024),
                "messages": messages,
                "system": system_prompt,
                "temperature": 0.9  # Higher for personality
            }
            
            response = requests.post(
                self.api_url,
                headers={
                    "x-api-key": self.api_key,
                    "content-type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json=request_data
            )
            
            if response.status_code != 200:
                return {"error": f"Claude API error: {response.status_code}"}
            
            result = response.json()
            reply = result['content'][0]['text'] if result.get('content') else ""
            
            # Add persona callouts if appropriate
            if persona.get('callouts') and len(reply) < 100:
                import random
                callout = random.choice(persona['callouts'])
                reply = f"{reply}\n\n_{callout}_"
            
            return {
                "status": "success",
                "reply": reply,
                "persona": persona_name,
                "tone": persona.get('tone')
            }
            
        except Exception as e:
            logger.error(f"Persona chat error: {e}")
            return {"error": str(e)}
    
    def handle_reasoning(self, payload: Dict) -> Dict:
        """Handle complex reasoning tasks"""
        try:
            prompt = payload.get('prompt', '')
            
            # Build reasoning-focused prompt
            system_prompt = """You are an expert at complex reasoning and analysis.
            Break down problems step-by-step, consider multiple perspectives,
            and provide thorough, logical explanations."""
            
            # Use chain-of-thought prompting
            enhanced_prompt = f"""Please analyze this carefully:

{prompt}

Think through this step-by-step:
1. Identify the key components
2. Consider different approaches
3. Evaluate trade-offs
4. Provide your reasoning
5. State your conclusion"""
            
            messages = [{"role": "user", "content": enhanced_prompt}]
            
            request_data = {
                "model": self.default_model,
                "max_tokens": 2048,
                "messages": messages,
                "system": system_prompt,
                "temperature": 0.3  # Lower for logical reasoning
            }
            
            response = requests.post(
                self.api_url,
                headers={
                    "x-api-key": self.api_key,
                    "content-type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json=request_data
            )
            
            if response.status_code != 200:
                return {"error": f"Claude API error: {response.status_code}"}
            
            result = response.json()
            analysis = result['content'][0]['text'] if result.get('content') else ""
            
            return {
                "status": "success",
                "analysis": analysis,
                "reasoning_type": "step-by-step"
            }
            
        except Exception as e:
            logger.error(f"Reasoning error: {e}")
            return {"error": str(e)}
    
    def handle_summarize(self, payload: Dict) -> Dict:
        """Handle text summarization"""
        try:
            text = payload.get('text', '')
            if not text:
                return {"error": "No text to summarize"}
            
            summary_type = payload.get('summary_type', 'concise')
            
            prompts = {
                'concise': "Provide a brief, concise summary of the key points:",
                'detailed': "Provide a detailed summary with main points and supporting details:",
                'bullet': "Summarize the following in bullet points:",
                'executive': "Provide an executive summary suitable for decision-makers:"
            }
            
            prompt = f"{prompts.get(summary_type, prompts['concise'])}\n\n{text}"
            
            messages = [{"role": "user", "content": prompt}]
            
            request_data = {
                "model": self.default_model,
                "max_tokens": 500,
                "messages": messages,
                "temperature": 0.3
            }
            
            response = requests.post(
                self.api_url,
                headers={
                    "x-api-key": self.api_key,
                    "content-type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json=request_data
            )
            
            if response.status_code != 200:
                return {"error": f"Claude API error: {response.status_code}"}
            
            result = response.json()
            summary = result['content'][0]['text'] if result.get('content') else ""
            
            return {
                "status": "success",
                "summary": summary,
                "summary_type": summary_type,
                "original_length": len(text),
                "summary_length": len(summary)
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
        """Build messages array with conversation history"""
        messages = []
        
        # Add conversation history if present
        if payload.get('history'):
            for msg in payload['history']:
                messages.append(msg)
        
        # Add current prompt
        messages.append({"role": "user", "content": prompt})
        
        return messages
    
    def _build_system_prompt(self, payload: Dict) -> str:
        """Build system prompt based on settings"""
        parts = []
        
        # [CLAUDE ENHANCEMENT] - Language and cultural context
        language_context = payload.get('language_context', {})
        if language_context:
            user_language = language_context.get('user_language', 'en')
            language_name = language_context.get('language_name', 'English')
            cultural_context = language_context.get('cultural_context', {})
            region = cultural_context.get('region', 'US')
            formality = cultural_context.get('formality', 'neutral')
            rtl = cultural_context.get('rtl', False)
            
            if user_language != 'en':
                parts.append(f"Respond in {language_name} ({user_language}) unless specifically asked for English.")
                parts.append(f"Adapt your communication style to be culturally appropriate for {region}.")
                
                if formality == 'formal':
                    parts.append("Use formal language and respectful tone.")
                elif formality == 'polite':
                    parts.append("Use polite, courteous language with appropriate honorifics.")
                elif formality == 'casual':
                    parts.append("You can use casual, friendly language.")
                else:
                    parts.append("Use professional but approachable tone.")
                
                if rtl:
                    parts.append("Remember this is a right-to-left language context.")
                
                parts.append("For technical terms, you may use English terms but explain them in the user's language.")
        
        # Tone
        tone = payload.get('tone', 'directive')
        tone_map = {
            'directive': "Be direct, concise, and action-oriented. Focus on what needs to be done.",
            'whimsical': "Be creative, playful, and imaginative. Use metaphors and creative language.",
            'motivational': "Be encouraging, energetic, and inspiring. Help build confidence.",
            'chill': "Be relaxed, casual, and friendly. Keep things light and easy-going.",
            'direct': "Be straightforward and to the point. No fluff.",
            'aggressive': "Be bold, assertive, and push for action. Challenge when needed."
        }
        parts.append(tone_map.get(tone, "Be helpful and thorough."))
        
        # Fluff level
        fluff_level = payload.get('fluff_level', 1)
        if fluff_level == 0:
            parts.append("Be extremely concise. Minimal elaboration.")
        elif fluff_level == 1:
            parts.append("Be focused and efficient in responses.")
        elif fluff_level >= 3:
            parts.append("Be expressive and elaborate. Add color and detail.")
        
        # Filter level
        filter_level = payload.get('filter_level', 'pg')
        if filter_level == 'off':
            parts.append("No content restrictions.")
        elif filter_level == 'teen':
            parts.append("Keep content appropriate for teenagers.")
        else:
            parts.append("Keep content family-friendly.")
        
        # Emoji usage
        emoji_bank = payload.get('emoji_bank', [])
        if emoji_bank:
            emoji_str = ' '.join(emoji_bank[:3])
            parts.append(f"Occasionally use these emojis for emphasis: {emoji_str}")
        
        return " ".join(parts)
    
    def _build_persona_prompt(self, persona: Dict) -> str:
        """Build detailed persona system prompt"""
        prompt_parts = [
            f"You are {persona['name']}.",
            persona.get('description', ''),
            f"Your communication style is {persona.get('tone', 'balanced')}.",
        ]
        
        if persona.get('example_replies'):
            prompt_parts.append("You speak in a style similar to these examples:")
            for example in persona['example_replies'][:2]:
                prompt_parts.append(f'"{example}"')
        
        if persona.get('callouts'):
            prompt_parts.append(f"Your catchphrases include: {', '.join(persona['callouts'])}")
        
        return "\n".join(prompt_parts)
    
    def _load_persona(self, persona_name: str) -> Optional[Dict]:
        """Load persona configuration"""
        try:
            persona_path = Path('frontend/src/data/personas.json')
            if persona_path.exists():
                with open(persona_path, 'r') as f:
                    data = json.load(f)
                    for persona in data.get('personas', []):
                        if persona['name'] == persona_name:
                            return persona
        except Exception as e:
            logger.error(f"Failed to load persona: {e}")
        
        return None
    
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
    
    def _save_content_to_file(self, content: str, content_type: str, payload: Dict) -> str:
        """Save generated content to file"""
        try:
            output_dir = Path('output')
            output_dir.mkdir(exist_ok=True)
            
            ext_map = {
                'article': '.md',
                'story': '.txt',
                'report': '.md',
                'essay': '.md',
                'script': '.txt'
            }
            extension = ext_map.get(content_type, '.txt')
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{content_type}_{timestamp}{extension}"
            filepath = output_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"Saved content to {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Failed to save content: {e}")
            return None

# Plugin metadata
__version__ = "1.0.0"
__description__ = "Claude integration for advanced chat and content generation"
__author__ = "CAT CHAT Team"
__requirements__ = ["requests"]
