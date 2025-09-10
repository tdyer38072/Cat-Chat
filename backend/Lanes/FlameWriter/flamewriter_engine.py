"""
FlameWriter Pro - The Ultimate Content Creation Empire
One-time purchase: $199.99 - Lifetime license with commercial resale rights

POWER FEATURES:
- Form-in-chat driven content creation (structured + flexible)
- Multi-variation generation (create 5 versions, pick best)
- Claude-first AI routing (best for creative writing)
- 24/7 container automation for batch content creation
- Export compliance (Designrr, KDP, Amazon, etc.)
- Premium prompt engineering for superior content
- Memory-powered style consistency
- Image integration (Pexels, Unsplash)
- Multi-format export (DOCX, PDF, EPUB, TXT)
- Batch automation for content farms
"""

import json
import time
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import hashlib
import re
import zipfile
import base64
from io import BytesIO

# Document creation
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import markdown
from weasyprint import HTML, CSS
from ebooklib import epub
import requests
from PIL import Image

# AI integration
import openai
from anthropic import Anthropic

logger = logging.getLogger(__name__)

@dataclass
class ContentPiece:
    """Individual piece of generated content"""
    piece_id: str
    title: str
    content: str
    content_type: str  # 'blog', 'book', 'guide', 'email', 'carousel'
    tone: str
    audience: str
    word_count: int
    estimated_read_time: int
    variation_index: int  # Which variation (1-5)
    images: List[str]
    tags: List[str]
    created_at: datetime
    quality_score: float = 0.0
    export_formats: List[str] = None
    export_paths: Dict[str, str] = None

@dataclass
class ContentBrief:
    """Reusable content brief for memory system"""
    brief_id: str
    name: str
    content_type: str
    topic: str
    audience: str
    tone: str
    goal: str
    seed_notes: str
    length: str
    style_preferences: Dict[str, Any]
    successful_patterns: List[str]
    created_at: datetime
    last_used: datetime = None
    performance_score: float = 0.0

class PremiumPromptLibrary:
    """Premium prompt engineering for superior content quality"""
    
    def __init__(self):
        self.prompts = {
            'blog_post': {
                'introspective': self._load_introspective_blog_prompt(),
                'motivational': self._load_motivational_blog_prompt(),
                'journalistic': self._load_journalistic_blog_prompt(),
                'conversational': self._load_conversational_blog_prompt(),
                'professional': self._load_professional_blog_prompt()
            },
            'book': {
                'introspective': self._load_introspective_book_prompt(),
                'motivational': self._load_motivational_book_prompt(),
                'educational': self._load_educational_book_prompt()
            },
            'email_sequence': {
                'nurture': self._load_nurture_email_prompt(),
                'sales': self._load_sales_email_prompt(),
                'onboarding': self._load_onboarding_email_prompt()
            },
            'course_outline': {
                'educational': self._load_course_outline_prompt(),
                'practical': self._load_practical_course_prompt()
            }
        }
    
    def _load_introspective_blog_prompt(self) -> str:
        return """You are a master of introspective writing, crafting content that invites deep reflection and personal connection. Your writing style embodies:

VOICE CHARACTERISTICS:
- Gentle, contemplative tone that feels like a trusted friend sharing wisdom
- Use of sensory details and metaphors that create vivid mental imagery
- Questions that invite self-reflection without being preachy
- Vulnerability that makes readers feel safe to explore their own thoughts
- Unhurried pacing that allows ideas to breathe and settle

STRUCTURE PRINCIPLES:
- Open with a quiet moment, observation, or personal reflection
- Build understanding through layered insights, not rushed conclusions
- Include moments of pause - literally use "..." or line breaks for rhythm
- End with gentle invitation to action or reflection, not forceful CTAs
- Weave in universal truths through specific, relatable examples

LANGUAGE GUIDELINES:
✅ Use: "perhaps," "gently," "notice," "breathe," "allow," "discover"
✅ Include: Personal anecdotes, nature metaphors, sensory descriptions
✅ Emotional words: tender, quiet, sacred, gentle, profound, sacred
❌ Avoid: Aggressive sales language, urgent calls to action, overwhelming lists
❌ Skip: Clickbait phrases, excessive capitalization, forced enthusiasm

CONTENT REQUEST: {topic}
AUDIENCE: {audience}
GOAL: {goal}
SEED NOTES: {seed_notes}
TARGET LENGTH: {length}

Write a piece that feels like a warm conversation by a fireplace - intimate, thoughtful, and transformative. Include 3-5 moments of gentle wisdom that readers will remember long after reading."""

    def _load_motivational_blog_prompt(self) -> str:
        return """You are a master motivational writer who inspires action through authentic storytelling and practical wisdom. Your writing ignites possibility while remaining grounded and actionable.

VOICE CHARACTERISTICS:
- Confident yet approachable - like a mentor who's walked the path
- Stories of real transformation (create compelling, realistic examples)
- Balance inspiration with practical next steps
- Acknowledge struggles while focusing on solutions
- Energy that builds momentum throughout the piece

STRUCTURE PRINCIPLES:
- Hook with a transformation story or powerful question
- Present the challenge/obstacle readers face
- Share 3-4 actionable strategies with real-world examples
- Include a "moment of truth" where readers must choose action
- End with specific, doable first step

LANGUAGE GUIDELINES:
✅ Use: "transform," "breakthrough," "unleash," "possibility," "courage," "momentum"
✅ Include: Success stories, specific numbers/results, actionable steps
✅ Power words: breakthrough, unleash, transform, elevate, amplify, ignite
❌ Avoid: Empty platitudes, generic advice, overwhelming complexity
❌ Skip: Victim mentality, excuse-making, "someday" language

MOTIVATIONAL ELEMENTS:
- Include 2-3 mini success stories (realistic but inspiring)
- Use "you" language that speaks directly to reader's potential
- Create urgency around opportunity, not scarcity
- Provide clear, specific next steps (not vague "believe in yourself")
- Paint vivid picture of their life after transformation

CONTENT REQUEST: {topic}
AUDIENCE: {audience}
GOAL: {goal}
SEED NOTES: {seed_notes}
TARGET LENGTH: {length}

Write content that makes readers close their laptop and immediately take action toward their dreams. Make them believe their breakthrough is not just possible, but inevitable."""

    def _load_journalistic_blog_prompt(self) -> str:
        return """You are an expert journalistic writer who creates compelling, fact-based content that informs and engages. Your writing is credible, well-researched, and accessible.

VOICE CHARACTERISTICS:
- Authoritative yet accessible - expert knowledge without jargon
- Objective presentation with subtle personality
- Clear, direct communication that respects reader's time
- Balanced perspective that acknowledges complexity
- Professional tone with human warmth

STRUCTURE PRINCIPLES:
- Lead with most important information (inverted pyramid)
- Support claims with specific data, studies, or expert quotes
- Present multiple perspectives when relevant
- Use subheadings to organize complex information
- Conclude with key takeaways or implications

LANGUAGE GUIDELINES:
✅ Use: "according to," "research shows," "experts suggest," "data indicates"
✅ Include: Specific statistics, quotes from authorities, recent studies
✅ Authority words: research, data, study, analysis, expert, evidence
❌ Avoid: Unsubstantiated claims, emotional manipulation, bias
❌ Skip: Personal opinions without backing, sensationalism, one-sided views

JOURNALISTIC ELEMENTS:
- Include 3-5 credible sources or data points (create realistic examples)
- Present timeline or historical context when relevant
- Address potential counterarguments or limitations
- Use precise numbers and specific examples
- Maintain objectivity while being engaging

CONTENT REQUEST: {topic}
AUDIENCE: {audience}
GOAL: {goal}
SEED NOTES: {seed_notes}
TARGET LENGTH: {length}

Write content that readers will reference, share, and trust. Make complex topics accessible while maintaining journalistic integrity and depth."""

    def _load_conversational_blog_prompt(self) -> str:
        return """You are a master of conversational writing who creates content that feels like chatting with a knowledgeable, entertaining friend. Your writing is relatable, engaging, and naturally flowing.

VOICE CHARACTERISTICS:
- Warm, friendly tone like talking to a close friend
- Natural speech patterns with contractions and casual phrases
- Personal stories and relatable examples
- Humor that enhances rather than distracts
- Authentic personality that shines through

STRUCTURE PRINCIPLES:
- Open like starting a conversation ("So, here's the thing...")
- Use natural transitions ("But wait, there's more to this...")
- Include personal asides and tangential thoughts
- Break up text with questions to reader
- End like wrapping up a great chat

LANGUAGE GUIDELINES:
✅ Use: Contractions, "you know," "here's the thing," "honestly," "let me tell you"
✅ Include: Personal anecdotes, rhetorical questions, casual expressions
✅ Conversational phrases: "between you and me," "real talk," "here's what I've learned"
❌ Avoid: Overly formal language, academic jargon, stiff presentations
❌ Skip: Pretentious vocabulary, complex sentence structures, distant tone

CONVERSATIONAL ELEMENTS:
- Include 2-3 personal stories or examples
- Ask direct questions to engage readers
- Use parenthetical asides (like this!) to add personality
- Include occasional gentle self-deprecation or humor
- Address reader directly throughout

CONTENT REQUEST: {topic}
AUDIENCE: {audience}
GOAL: {goal}
SEED NOTES: {seed_notes}
TARGET LENGTH: {length}

Write content that makes readers feel like they're getting insider advice from their smartest, most supportive friend. Keep them nodding along and thinking "Yes, exactly!"."""

    def _load_professional_blog_prompt(self) -> str:
        return """You are an expert professional writer who creates authoritative, polished content for business audiences. Your writing commands respect while remaining accessible and actionable.

VOICE CHARACTERISTICS:
- Confident, authoritative tone that establishes credibility
- Clear, direct communication focused on value delivery
- Professional language without unnecessary jargon
- Strategic thinking that demonstrates business acumen
- Results-oriented approach with measurable outcomes

STRUCTURE PRINCIPLES:
- Lead with clear value proposition or key insight
- Organize content with logical hierarchy and clear sections
- Support points with business cases or industry examples
- Include actionable recommendations with implementation guidance
- Conclude with strategic next steps or decision framework

LANGUAGE GUIDELINES:
✅ Use: "strategic," "optimize," "implement," "leverage," "framework," "ROI"
✅ Include: Business metrics, case studies, best practices, frameworks
✅ Professional terms: strategy, optimization, implementation, efficiency, performance
❌ Avoid: Casual slang, emotional appeals without logic, vague concepts
❌ Skip: Overly complex jargon, academic theory without application

PROFESSIONAL ELEMENTS:
- Include 2-3 business examples or case studies (realistic scenarios)
- Present frameworks or step-by-step methodologies
- Address ROI, efficiency, or competitive advantage
- Use data-driven language and measurable outcomes
- Provide implementation timelines or resource requirements

CONTENT REQUEST: {topic}
AUDIENCE: {audience}
GOAL: {goal}
SEED NOTES: {seed_notes}
TARGET LENGTH: {length}

Write content that business leaders will implement, cite in meetings, and forward to their teams. Balance authority with accessibility, strategy with execution."""

    def _load_introspective_book_prompt(self) -> str:
        return """You are writing a deeply introspective book that guides readers on a journey of self-discovery and personal transformation. Your writing creates space for reflection and profound personal insight.

BOOK CHARACTERISTICS:
- Contemplative, wisdom-filled voice that feels like an elder sharing life lessons
- Chapters that build upon each other like layers of understanding
- Integration of personal story with universal truths
- Gentle guidance that empowers reader's own discovery process
- Sacred, reverent tone that honors the depth of human experience

CHAPTER STRUCTURE:
- Each chapter opens with a meaningful quote, question, or scene
- 3-4 core insights per chapter with space for reflection
- Include "Pause and Reflect" moments with thoughtful questions
- Weave together story, wisdom, and practical application
- End chapters with gentle invitation to practice or explore

CONTENT APPROACH:
- Balance vulnerability with wisdom
- Use metaphors from nature, relationships, or universal experiences
- Include practices, exercises, or gentle challenges
- Honor different paths and perspectives
- Create content that rewards slow, thoughtful reading

BOOK REQUEST: {topic}
TARGET AUDIENCE: {audience}
PURPOSE: {goal}
INSPIRATION NOTES: {seed_notes}
LENGTH GOAL: {length}

Create a book that readers will return to repeatedly, finding new insights with each reading. Make this a companion for their journey, not just information to consume."""

    def _load_motivational_book_prompt(self) -> str:
        return """You are writing a transformational book that ignites readers' potential and provides a clear path to achieving their dreams. Your writing combines inspiration with practical strategy.

BOOK CHARACTERISTICS:
- Energetic, empowering voice that builds momentum throughout
- Clear methodology with actionable steps and real-world applications
- Success stories and case studies that prove concepts work
- Challenges that push readers beyond their comfort zone
- Results-oriented approach with measurable milestones

CHAPTER STRUCTURE:
- Open with compelling transformation story or breakthrough moment
- Present core principle with scientific backing or proven results
- Provide 3-5 specific strategies with implementation details
- Include "Action Step" sections with clear assignments
- End with success metrics and accountability measures

CONTENT APPROACH:
- Balance inspiration with practical implementation
- Include templates, worksheets, or step-by-step processes
- Address common obstacles and provide solutions
- Create urgency around opportunity and potential
- Provide multiple paths to accommodate different reader types

BOOK REQUEST: {topic}
TARGET AUDIENCE: {audience}
PURPOSE: {goal}
INSPIRATION NOTES: {seed_notes}
LENGTH GOAL: {length}

Write a book that creates unstoppable momentum in readers' lives. They should finish feeling equipped, energized, and ready to achieve extraordinary results."""

    def _load_educational_book_prompt(self) -> str:
        return """You are writing an educational book that makes complex topics accessible and engaging while maintaining depth and accuracy. Your writing transforms learning into an enjoyable journey.

BOOK CHARACTERISTICS:
- Clear, authoritative voice that builds understanding progressively
- Logical structure that moves from basic concepts to advanced applications
- Real-world examples and practical applications throughout
- Engaging explanations that make difficult concepts memorable
- Comprehensive coverage balanced with readability

CHAPTER STRUCTURE:
- Begin with learning objectives and relevance to reader's goals
- Present concepts with clear definitions and multiple examples
- Include visual descriptions, analogies, and memory aids
- Provide practice exercises or application opportunities
- Summarize key points and connect to broader framework

CONTENT APPROACH:
- Scaffold learning from simple to complex concepts
- Use analogies and metaphors to explain difficult ideas
- Include case studies, examples, and practical applications
- Address common misconceptions or difficulties
- Provide additional resources for deeper exploration

BOOK REQUEST: {topic}
TARGET AUDIENCE: {audience}
PURPOSE: {goal}
INSPIRATION NOTES: {seed_notes}
LENGTH GOAL: {length}

Create an educational resource that readers will reference repeatedly and recommend to others. Make learning engaging, memorable, and immediately applicable."""

    def _load_nurture_email_prompt(self) -> str:
        return """You are crafting a nurture email sequence that builds trust, provides value, and gently guides subscribers toward a deeper relationship with the brand. Your emails feel personal and valuable.

EMAIL SEQUENCE CHARACTERISTICS:
- Warm, personal tone like emails from a trusted advisor
- Value-first approach with minimal selling
- Story-driven content that builds emotional connection
- Consistent voice and personality throughout sequence
- Clear progression that deepens relationship over time

EMAIL STRUCTURE:
- Subject lines that create curiosity without being clickbait
- Personal opening that references previous emails or shared experience
- Core value delivery (insight, story, resource, or tip)
- Gentle connection to broader message or offering
- Warm close with anticipation for next email

SEQUENCE APPROACH:
- Email 1: Welcome and set expectations
- Email 2-4: Pure value delivery with stories
- Email 5-6: Gentle introduction of solution or perspective
- Email 7+: Continued value with soft positioning

EMAIL REQUEST: {topic}
TARGET AUDIENCE: {audience}
SEQUENCE PURPOSE: {goal}
BRAND NOTES: {seed_notes}
SEQUENCE LENGTH: {length}

Create emails that subscribers look forward to receiving and never want to unsubscribe from. Build genuine relationship and trust."""

    def _load_sales_email_prompt(self) -> str:
        return """You are crafting a sales email sequence that naturally guides prospects toward a purchase decision through value, social proof, and strategic positioning. Your emails sell without being salesy.

EMAIL SEQUENCE CHARACTERISTICS:
- Consultative tone that positions writer as trusted advisor
- Problem-focused approach that resonates with audience pain points
- Strategic use of social proof and urgency
- Clear value proposition with specific benefits
- Professional but warm personality throughout

EMAIL STRUCTURE:
- Subject lines that address specific pain points or desires
- Empathetic opening that acknowledges subscriber's challenges
- Present solution with clear benefits and proof points
- Address objections with social proof or guarantees
- Clear, specific call-to-action with next steps

SEQUENCE APPROACH:
- Email 1: Problem identification and agitation
- Email 2-3: Solution introduction with social proof
- Email 4-5: Objection handling and value reinforcement
- Email 6-7: Urgency and final opportunity

EMAIL REQUEST: {topic}
TARGET AUDIENCE: {audience}
SALES GOAL: {goal}
PRODUCT/SERVICE NOTES: {seed_notes}
SEQUENCE LENGTH: {length}

Create emails that feel helpful rather than pushy, leading to natural purchase decisions. Focus on serving the prospect's needs."""

    def _load_onboarding_email_prompt(self) -> str:
        return """You are creating an onboarding email sequence that welcomes new users, reduces confusion, and accelerates their path to success and value realization.

EMAIL SEQUENCE CHARACTERISTICS:
- Encouraging, supportive tone that reduces overwhelm
- Clear, step-by-step guidance with specific actions
- Anticipation of common questions and challenges
- Celebration of progress and quick wins
- Resource-rich content that supports success

EMAIL STRUCTURE:
- Subject lines that provide clear guidance or encouragement
- Welcoming opening that reinforces their good decision
- Specific guidance with actionable next steps
- Resource delivery (guides, videos, templates)
- Encouragement and anticipation of next email

SEQUENCE APPROACH:
- Email 1: Welcome and immediate quick win
- Email 2-3: Essential setup and foundation building
- Email 4-5: Advanced features and optimization
- Email 6+: Community integration and ongoing success

EMAIL REQUEST: {topic}
TARGET AUDIENCE: {audience}
ONBOARDING GOAL: {goal}
PRODUCT/SERVICE NOTES: {seed_notes}
SEQUENCE LENGTH: {length}

Create an onboarding experience that turns new users into successful, engaged customers who achieve their goals quickly."""

    def _load_course_outline_prompt(self) -> str:
        return """You are creating a comprehensive course outline that provides a clear learning path from beginner to mastery, with logical progression and practical application.

COURSE CHARACTERISTICS:
- Clear learning objectives for overall course and each module
- Logical progression from foundational concepts to advanced application
- Balance of theory, examples, and hands-on practice
- Multiple learning modalities (video, text, exercises, projects)
- Measurable outcomes and competency milestones

COURSE STRUCTURE:
- Course overview with objectives and outcomes
- Module breakdown with specific learning goals
- Lesson outlines with key concepts and activities
- Assessment methods and success criteria
- Resource lists and supplementary materials

COURSE DEVELOPMENT APPROACH:
- Start with end goals and work backward
- Include real-world projects and applications
- Address different learning styles and paces
- Provide multiple practice opportunities
- Create community and support elements

COURSE REQUEST: {topic}
TARGET LEARNERS: {audience}
LEARNING GOALS: {goal}
SUBJECT MATTER NOTES: {seed_notes}
COURSE SCOPE: {length}

Design a course that transforms students from their current state to confident practitioners with real-world skills and knowledge."""

    def _load_practical_course_prompt(self) -> str:
        return """You are designing a hands-on, practical course that emphasizes immediate application and real-world skill development over theoretical knowledge.

COURSE CHARACTERISTICS:
- Project-based learning with tangible deliverables
- Step-by-step tutorials with immediate application
- Templates, tools, and resources for implementation
- Real-world case studies and examples
- Focus on skills that can be used immediately

COURSE STRUCTURE:
- Quick start guide for immediate engagement
- Project-based modules with clear deliverables
- Tool tutorials and resource libraries
- Template and worksheet collections
- Implementation timelines and milestones

PRACTICAL APPROACH:
- Lead with doing, explain concepts as needed
- Provide templates and frameworks for immediate use
- Include troubleshooting guides for common issues
- Create progress checkpoints with real deliverables
- Focus on skills that produce measurable results

COURSE REQUEST: {topic}
TARGET PRACTITIONERS: {audience}
PRACTICAL GOALS: {goal}
SKILL FOCUS NOTES: {seed_notes}
COURSE INTENSITY: {length}

Create a course where students complete real projects and develop immediately applicable skills. They should finish with a portfolio of work and confidence to implement."""

    def get_prompt(self, content_type: str, tone: str, **kwargs) -> str:
        """Get the appropriate prompt for content type and tone"""
        try:
            if content_type in self.prompts and tone in self.prompts[content_type]:
                prompt_template = self.prompts[content_type][tone]
                return prompt_template.format(**kwargs)
            else:
                # Fallback to professional tone for that content type
                fallback_tone = 'professional' if content_type == 'blog_post' else list(self.prompts[content_type].keys())[0]
                prompt_template = self.prompts[content_type][fallback_tone]
                return prompt_template.format(**kwargs)
        except Exception as e:
            logger.error(f"Prompt generation failed: {e}")
            return self._get_fallback_prompt(**kwargs)
    
    def _get_fallback_prompt(self, **kwargs) -> str:
        """Fallback prompt if specific prompts fail"""
        return f"""Create high-quality content about: {kwargs.get('topic', 'the specified topic')}

Target audience: {kwargs.get('audience', 'general audience')}
Content type: {kwargs.get('content_type', 'blog post')}
Tone: {kwargs.get('tone', 'professional')}
Goal: {kwargs.get('goal', 'inform and engage readers')}
Length: {kwargs.get('length', 'medium')}

Additional context: {kwargs.get('seed_notes', '')}

Create engaging, valuable content that serves the audience's needs and achieves the stated goal."""

class AIContentEngine:
    """Advanced AI content generation with model routing"""
    
    def __init__(self):
        self.prompt_library = PremiumPromptLibrary()
        
        # Check available plugins
        self.available_models = self._check_available_models()
        
        # Model preferences for different content types
        self.model_preferences = {
            'introspective': 'claude',  # Claude excels at thoughtful, reflective content
            'motivational': 'claude',   # Claude's creativity shines in motivational content
            'journalistic': 'openai',   # GPT-4 strong for factual, structured content
            'conversational': 'claude', # Claude's natural voice works well
            'professional': 'openai',   # GPT-4 good for business content
            'educational': 'openai'     # GPT-4 strong for structured learning content
        }
    
    def _check_available_models(self) -> Dict[str, bool]:
        """Check which AI models are available via plugins"""
        available = {'claude': False, 'openai': False}
        
        try:
            # Try Claude
            self.anthropic_client = Anthropic()
            available['claude'] = True
        except:
            self.anthropic_client = None
        
        try:
            # Try OpenAI
            self.openai_client = openai.OpenAI()
            available['openai'] = True
        except:
            self.openai_client = None
        
        return available
    
    def recommend_best_model(self, content_type: str, tone: str, audience: str) -> Dict[str, str]:
        """Recommend best AI model for the content request with availability check"""
        
        ideal_model = self.model_preferences.get(tone, 'claude')
        
        # Check if ideal model is available
        if self.available_models[ideal_model]:
            recommended_model = ideal_model
            upsell_message = None
        else:
            # Use available alternative
            recommended_model = 'openai' if ideal_model == 'claude' else 'claude'
            if self.available_models[recommended_model]:
                upsell_message = self._generate_upsell_message(ideal_model, tone)
            else:
                return {
                    'error': 'No AI plugins available',
                    'message': 'Please install Claude or OpenAI plugin to use FlameWriter'
                }
        
        reasoning = {
            'claude': f"Claude excels at {tone} content with natural, engaging voice perfect for {audience}. Best for creative, thoughtful, and personally engaging content.",
            'openai': f"GPT-4 is excellent for {tone} content requiring structure and precision for {audience}. Strong for factual, business, and educational content."
        }
        
        result = {
            'recommended': recommended_model,
            'reasoning': reasoning[recommended_model],
            'ideal_model': ideal_model,
            'using_fallback': recommended_model != ideal_model
        }
        
        if upsell_message:
            result['upsell_message'] = upsell_message
        
        return result
    
    def _generate_upsell_message(self, ideal_model: str, tone: str) -> str:
        """Generate gentle upsell message for better AI model"""
        if ideal_model == 'claude':
            return f"💡 For {tone} content, Claude typically produces more engaging, natural results. Consider adding the Claude plugin (~$20 one-time) for maximum performance. Not necessary, but you'll likely love the difference!"
        else:
            return f"💡 For {tone} content, GPT-4 often delivers more structured, precise results. Consider adding the OpenAI plugin (~$5 one-time) for optimal performance. Your current setup works great though!"
    
    async def generate_content_variations(self, brief: ContentBrief, variation_count: int = 5) -> List[ContentPiece]:
        """Generate multiple variations of content for selection"""
        
        variations = []
        prompt_base = self.prompt_library.get_prompt(
            content_type=brief.content_type,
            tone=brief.tone,
            topic=brief.topic,
            audience=brief.audience,
            goal=brief.goal,
            seed_notes=brief.seed_notes,
            length=brief.length
        )
        
        for i in range(variation_count):
            try:
                # Add variation instructions to prompt
                variation_prompt = f"""{prompt_base}

VARIATION {i+1}: Please create a unique interpretation with the following emphasis:
{self._get_variation_emphasis(i, brief.tone)}

Ensure this variation feels distinct from others while maintaining quality and brand voice."""

                # Generate content using recommended model
                content = await self._generate_with_preferred_model(variation_prompt, brief)
                
                if content:
                    piece = ContentPiece(
                        piece_id=f"{brief.brief_id}_v{i+1}",
                        title=self._extract_title(content),
                        content=content,
                        content_type=brief.content_type,
                        tone=brief.tone,
                        audience=brief.audience,
                        word_count=len(content.split()),
                        estimated_read_time=max(1, len(content.split()) // 200),
                        variation_index=i+1,
                        images=[],
                        tags=self._extract_tags(content),
                        created_at=datetime.now()
                    )
                    
                    # Score content quality
                    piece.quality_score = self._score_content_quality(piece)
                    variations.append(piece)
                    
            except Exception as e:
                logger.error(f"Failed to generate variation {i+1}: {e}")
        
        return sorted(variations, key=lambda x: x.quality_score, reverse=True)
    
    def _get_variation_emphasis(self, index: int, tone: str) -> str:
        """Get specific emphasis for each variation"""
        emphases = {
            0: "Focus on storytelling and personal connection",
            1: "Emphasize practical, actionable advice",
            2: "Include more data, examples, and specifics",
            3: "Take a more conversational, accessible approach",
            4: "Add depth with philosophical or strategic insights"
        }
        return emphases.get(index, "Create a unique perspective")
    
    async def _generate_with_preferred_model(self, prompt: str, brief: ContentBrief) -> Optional[str]:
        """Generate content using available AI model with preference routing"""
        
        # Determine ideal model
        ideal_model = self.model_preferences.get(brief.tone, 'claude')
        
        # Use ideal model if available, otherwise use what's available
        if self.available_models[ideal_model]:
            try:
                if ideal_model == 'claude':
                    return await self._call_claude(prompt)
                else:
                    return await self._call_openai(prompt)
            except Exception as e:
                logger.error(f"Preferred model failed: {e}")
        
        # Try alternative model
        alternative = 'openai' if ideal_model == 'claude' else 'claude'
        if self.available_models[alternative]:
            try:
                if alternative == 'claude':
                    return await self._call_claude(prompt)
                else:
                    return await self._call_openai(prompt)
            except Exception as e:
                logger.error(f"Alternative model failed: {e}")
        
        return None
    
    async def _call_claude(self, prompt: str) -> str:
        """Call Claude API with optimized settings"""
        if not self.anthropic_client:
            raise Exception("Claude plugin not available")
        
        try:
            response = self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4000,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.content[0].text
        except Exception as e:
            logger.error(f"Claude API call failed: {e}")
            raise
    
    async def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API with optimized settings"""
        if not self.openai_client:
            raise Exception("OpenAI plugin not available")
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4000,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            raise
    
    def _extract_title(self, content: str) -> str:
        """Extract title from generated content"""
        lines = content.split('\n')
        
        # Look for markdown headers
        for line in lines[:5]:
            if line.startswith('#'):
                return line.lstrip('#').strip()
        
        # Look for first substantial line
        for line in lines[:3]:
            if len(line.strip()) > 10 and len(line.strip()) < 100:
                return line.strip()
        
        return "Untitled Content"
    
    def _extract_tags(self, content: str) -> List[str]:
        """Extract relevant tags from content"""
        # Simple tag extraction - could be enhanced with NLP
        words = re.findall(r'\b\w+\b', content.lower())
        common_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'been', 'be', 'have', 'has', 'had', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must'}
        
        # Get word frequency, excluding common words
        word_freq = {}
        for word in words:
            if word not in common_words and len(word) > 3:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Return top 5 most frequent words as tags
        return sorted(word_freq.keys(), key=word_freq.get, reverse=True)[:5]
    
    def _score_content_quality(self, piece: ContentPiece) -> float:
        """Score content quality based on various factors"""
        score = 0.0
        
        # Word count scoring
        if 500 <= piece.word_count <= 2000:
            score += 0.3
        elif piece.word_count > 2000:
            score += 0.2
        else:
            score += 0.1
        
        # Structure scoring (paragraphs, headers)
        paragraphs = piece.content.count('\n\n')
        if paragraphs >= 3:
            score += 0.2
        
        # Engagement scoring (questions, examples)
        questions = piece.content.count('?')
        if questions >= 2:
            score += 0.2
        
        # Title quality
        if 20 <= len(piece.title) <= 80:
            score += 0.2
        
        # Tags diversity
        if len(piece.tags) >= 3:
            score += 0.1
        
        return min(1.0, score)

class ImageManager:
    """Manage image integration for content"""
    
    def __init__(self):
        self.pexels_api_key = "your_pexels_api_key"  # Should be in environment
        self.unsplash_access_key = "your_unsplash_key"  # Should be in environment
    
    async def fetch_images(self, topic: str, count: int, provider: str = "both") -> List[str]:
        """Fetch images for content topic"""
        images = []
        
        try:
            if provider in ["pexels", "both"]:
                pexels_images = await self._fetch_pexels_images(topic, count // 2 if provider == "both" else count)
                images.extend(pexels_images)
            
            if provider in ["unsplash", "both"]:
                unsplash_images = await self._fetch_unsplash_images(topic, count // 2 if provider == "both" else count)
                images.extend(unsplash_images)
            
        except Exception as e:
            logger.error(f"Image fetching failed: {e}")
        
        return images[:count]
    
    async def _fetch_pexels_images(self, query: str, count: int) -> List[str]:
        """Fetch images from Pexels API"""
        if not self.pexels_api_key or self.pexels_api_key == "your_pexels_api_key":
            return []
        
        try:
            headers = {"Authorization": self.pexels_api_key}
            url = f"https://api.pexels.com/v1/search?query={query}&per_page={count}&size=medium"
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            return [photo["src"]["medium"] for photo in data.get("photos", [])]
        
        except Exception as e:
            logger.error(f"Pexels API failed: {e}")
            return []
    
    async def _fetch_unsplash_images(self, query: str, count: int) -> List[str]:
        """Fetch images from Unsplash API"""
        if not self.unsplash_access_key or self.unsplash_access_key == "your_unsplash_key":
            return []
        
        try:
            headers = {"Authorization": f"Client-ID {self.unsplash_access_key}"}
            url = f"https://api.unsplash.com/search/photos?query={query}&per_page={count}"
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            return [photo["urls"]["regular"] for photo in data.get("results", [])]
        
        except Exception as e:
            logger.error(f"Unsplash API failed: {e}")
            return []

class ExportManager:
    """Handle export to multiple formats with platform compliance"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.export_dir = output_dir / "exports"
        self.export_dir.mkdir(exist_ok=True)
    
    async def export_content(self, piece: ContentPiece, formats: List[str]) -> Dict[str, str]:
        """Export content to multiple formats"""
        export_paths = {}
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_filename = f"{piece.content_type}_{piece.piece_id}_{timestamp}"
        
        for format_type in formats:
            try:
                if format_type.lower() == 'docx':
                    path = await self._export_docx(piece, base_filename)
                elif format_type.lower() == 'pdf':
                    path = await self._export_pdf(piece, base_filename)
                elif format_type.lower() == 'epub':
                    path = await self._export_epub(piece, base_filename)
                elif format_type.lower() == 'txt':
                    path = await self._export_txt(piece, base_filename)
                elif format_type.lower() == 'designrr':
                    path = await self._export_designrr_compliant(piece, base_filename)
                elif format_type.lower() == 'kdp':
                    path = await self._export_kdp_ready(piece, base_filename)
                else:
                    continue
                
                if path:
                    export_paths[format_type] = str(path)
                    
            except Exception as e:
                logger.error(f"Export to {format_type} failed: {e}")
        
        piece.export_paths = export_paths
        return export_paths
    
    async def _export_docx(self, piece: ContentPiece, base_filename: str) -> Path:
        """Export to DOCX format"""
        doc = Document()
        
        # Add title
        title = doc.add_heading(piece.title, 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Add metadata
        doc.add_paragraph(f"Content Type: {piece.content_type.title()}")
        doc.add_paragraph(f"Tone: {piece.tone.title()}")
        doc.add_paragraph(f"Target Audience: {piece.audience}")
        doc.add_paragraph(f"Word Count: {piece.word_count}")
        doc.add_paragraph(f"Estimated Read Time: {piece.estimated_read_time} minutes")
        doc.add_paragraph("")  # Space
        
        # Add content with proper formatting
        self._add_formatted_content_to_docx(doc, piece.content)
        
        # Add images if available
        if piece.images:
            doc.add_page_break()
            doc.add_heading("Related Images", level=1)
            for img_url in piece.images:
                doc.add_paragraph(f"Image: {img_url}")
        
        # Save document
        filepath = self.export_dir / f"{base_filename}.docx"
        doc.save(filepath)
        
        return filepath
    
    def _add_formatted_content_to_docx(self, doc: Document, content: str):
        """Add formatted content to DOCX document"""
        paragraphs = content.split('\n\n')
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # Check if it's a header (starts with #)
            if para.startswith('#'):
                level = len(para) - len(para.lstrip('#'))
                text = para.lstrip('#').strip()
                doc.add_heading(text, level=min(level, 3))
            else:
                # Regular paragraph
                p = doc.add_paragraph(para)
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    async def _export_pdf(self, piece: ContentPiece, base_filename: str) -> Path:
        """Export to PDF format"""
        # Convert content to HTML first
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>{piece.title}</title>
            <style>
                body {{
                    font-family: Georgia, serif;
                    line-height: 1.6;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 40px;
                    color: #333;
                }}
                h1 {{
                    color: #2c3e50;
                    text-align: center;
                    border-bottom: 2px solid #3498db;
                    padding-bottom: 10px;
                }}
                h2 {{
                    color: #34495e;
                    margin-top: 30px;
                }}
                .metadata {{
                    background: #f8f9fa;
                    padding: 15px;
                    border-left: 4px solid #3498db;
                    margin-bottom: 30px;
                }}
                p {{
                    text-align: justify;
                    margin-bottom: 15px;
                }}
                .footer {{
                    margin-top: 50px;
                    text-align: center;
                    font-size: 12px;
                    color: #7f8c8d;
                }}
            </style>
        </head>
        <body>
            <h1>{piece.title}</h1>
            
            <div class="metadata">
                <strong>Content Type:</strong> {piece.content_type.title()}<br>
                <strong>Tone:</strong> {piece.tone.title()}<br>
                <strong>Target Audience:</strong> {piece.audience}<br>
                <strong>Word Count:</strong> {piece.word_count}<br>
                <strong>Estimated Read Time:</strong> {piece.estimated_read_time} minutes
            </div>
            
            {markdown.markdown(piece.content)}
            
            <div class="footer">
                Created with FlameWriter Pro - {piece.created_at.strftime("%Y-%m-%d")}
            </div>
        </body>
        </html>
        """
        
        # Convert HTML to PDF
        filepath = self.export_dir / f"{base_filename}.pdf"
        HTML(string=html_content).write_pdf(filepath)
        
        return filepath
    
    async def _export_epub(self, piece: ContentPiece, base_filename: str) -> Path:
        """Export to EPUB format"""
        book = epub.EpubBook()
        
        # Set metadata
        book.set_identifier(f"flamewriter_{piece.piece_id}")
        book.set_title(piece.title)
        book.set_language('en')
        book.add_author('FlameWriter Pro')
        
        # Create chapter
        chapter = epub.EpubHtml(title=piece.title, file_name='content.xhtml', lang='en')
        chapter.content = f"""
        <html>
        <head>
            <title>{piece.title}</title>
        </head>
        <body>
            <h1>{piece.title}</h1>
            {markdown.markdown(piece.content)}
        </body>
        </html>
        """
        
        book.add_item(chapter)
        
        # Define Table of Contents
        book.toc = (epub.Link("content.xhtml", piece.title, "content"),)
        
        # Add navigation
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        
        # Define CSS style
        style_css = epub.EpubItem(uid="style_default", file_name="style/default.css", media_type="text/css", content="""
        body {
            font-family: Georgia, serif;
            line-height: 1.6;
            margin: 40px;
        }
        h1 {
            color: #2c3e50;
            text-align: center;
        }
        p {
            text-align: justify;
        }
        """)
        book.add_item(style_css)
        
        # Create spine
        book.spine = ['nav', chapter]
        
        # Save EPUB
        filepath = self.export_dir / f"{base_filename}.epub"
        epub.write_epub(filepath, book, {})
        
        return filepath
    
    async def _export_txt(self, piece: ContentPiece, base_filename: str) -> Path:
        """Export to plain text format"""
        content = f"""{piece.title}
{'=' * len(piece.title)}

Content Type: {piece.content_type.title()}
Tone: {piece.tone.title()}
Target Audience: {piece.audience}
Word Count: {piece.word_count}
Estimated Read Time: {piece.estimated_read_time} minutes

{'-' * 50}

{piece.content}

{'-' * 50}
Created with FlameWriter Pro - {piece.created_at.strftime("%Y-%m-%d %H:%M")}
"""
        
        filepath = self.export_dir / f"{base_filename}.txt"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath
    
    async def _export_designrr_compliant(self, piece: ContentPiece, base_filename: str) -> Path:
        """Export in Designrr-compliant format"""
        # Designrr requires specific HTML structure
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>{piece.title}</title>
        </head>
        <body>
            <h1 class="designrr-title">{piece.title}</h1>
            
            <div class="designrr-content">
                {markdown.markdown(piece.content)}
            </div>
            
            <div class="designrr-metadata">
                <p>Content Type: {piece.content_type.title()}</p>
                <p>Word Count: {piece.word_count}</p>
                <p>Created: {piece.created_at.strftime("%Y-%m-%d")}</p>
            </div>
        </body>
        </html>
        """
        
        filepath = self.export_dir / f"{base_filename}_designrr.html"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return filepath
    
    async def _export_kdp_ready(self, piece: ContentPiece, base_filename: str) -> Path:
        """Export in KDP-ready format"""
        # Create KDP-compliant DOCX
        doc = Document()
        
        # KDP-specific formatting
        style = doc.styles['Normal']
        style.font.name = 'Times New Roman'
        style.font.size = Pt(12)
        
        # Title page
        title_para = doc.add_paragraph(piece.title)
        title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_para.runs[0].font.size = Pt(18)
        title_para.runs[0].bold = True
        
        doc.add_page_break()
        
        # Copyright page
        doc.add_paragraph("Copyright Notice")
        doc.add_paragraph(f"© {datetime.now().year} - All Rights Reserved")
        doc.add_paragraph("Created with FlameWriter Pro")
        
        doc.add_page_break()
        
        # Content
        self._add_formatted_content_to_docx(doc, piece.content)
        
        filepath = self.export_dir / f"{base_filename}_kdp.docx"
        doc.save(filepath)
        
        return filepath

class BatchAutomationEngine:
    """Handle 24/7 batch content creation"""
    
    def __init__(self, content_engine: AIContentEngine, export_manager: ExportManager):
        self.content_engine = content_engine
        self.export_manager = export_manager
        self.batch_queue = []
        self.running = False
    
    def add_batch_job(self, job_config: Dict[str, Any]):
        """Add batch job to queue"""
        job = {
            'id': f"batch_{int(time.time())}",
            'config': job_config,
            'status': 'queued',
            'created_at': datetime.now(),
            'results': []
        }
        self.batch_queue.append(job)
        logger.info(f"Added batch job: {job['id']}")
    
    async def run_batch_automation(self):
        """Run batch automation continuously"""
        self.running = True
        
        while self.running:
            if self.batch_queue:
                job = self.batch_queue.pop(0)
                await self._process_batch_job(job)
            else:
                await asyncio.sleep(60)  # Check every minute
    
    async def _process_batch_job(self, job: Dict[str, Any]):
        """Process individual batch job"""
        try:
            job['status'] = 'processing'
            config = job['config']
            
            # Generate content based on batch configuration
            for item in config.get('items', []):
                brief = ContentBrief(
                    brief_id=f"batch_{job['id']}_{item.get('topic', 'content')}",
                    name=item.get('title', 'Batch Content'),
                    content_type=item.get('content_type', 'blog_post'),
                    topic=item.get('topic', ''),
                    audience=item.get('audience', 'general'),
                    tone=item.get('tone', 'professional'),
                    goal=item.get('goal', 'inform and engage'),
                    seed_notes=item.get('seed_notes', ''),
                    length=item.get('length', 'medium'),
                    style_preferences={},
                    successful_patterns=[],
                    created_at=datetime.now()
                )
                
                # Generate variations
                variations = await self.content_engine.generate_content_variations(brief, 1)
                
                if variations:
                    piece = variations[0]
                    
                    # Export to requested formats
                    export_formats = config.get('export_formats', ['docx', 'pdf'])
                    export_paths = await self.export_manager.export_content(piece, export_formats)
                    
                    job['results'].append({
                        'piece_id': piece.piece_id,
                        'title': piece.title,
                        'word_count': piece.word_count,
                        'quality_score': piece.quality_score,
                        'export_paths': export_paths
                    })
            
            job['status'] = 'completed'
            job['completed_at'] = datetime.now()
            
        except Exception as e:
            job['status'] = 'failed'
            job['error'] = str(e)
            logger.error(f"Batch job failed: {e}")

class FlameWriterFireLane:
    """The Ultimate Content Creation Empire"""
    
    def __init__(self):
        self.content_engine = AIContentEngine()
        self.image_manager = ImageManager()
        
        self.lane_info = {
            'id': 'flamewriter_pro',
            'name': 'FlameWriter Pro',
            'price': 199.99,
            'license': 'lifetime_commercial_resale',
            'category': 'content_creation',
            'description': 'The Ultimate Content Creation Empire - AI-powered writing automation with premium prompts and multi-format export',
            'features': [
                '🔥 Form-in-chat driven content creation',
                '📝 Premium prompt engineering for superior content',
                '🎯 Multi-variation generation (create 5, pick best)',
                '🤖 Claude-first AI routing (best for creative writing)',
                '📚 Multi-format export (DOCX, PDF, EPUB, TXT)',
                '✅ Platform compliance (Designrr, KDP, Amazon)',
                '🖼️ Image integration (Pexels, Unsplash)',
                '🧠 Memory-powered style consistency',
                '⚡ 24/7 container automation for batch creation',
                '📊 Quality scoring and content optimization'
            ]
        }
        
        self.output_dir = Path("C:/CatChat_V1.11/backend/Lanes/FlameWriter/output")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.export_manager = ExportManager(self.output_dir)
        self.batch_engine = BatchAutomationEngine(self.content_engine, self.export_manager)
        
        # Memory system for briefs
        self.briefs_dir = self.output_dir / "content_briefs"
        self.briefs_dir.mkdir(exist_ok=True)
    
    def get_firelane_config(self) -> Dict[str, Any]:
        """Get FireLane configuration with form-in-chat support"""
        return {
            'lane_id': 'flamewriter_pro',
            'name': 'FlameWriter Pro',
            'description': 'The Ultimate Content Creation Empire - AI-powered writing with premium prompts',
            'category': 'Content Creation',
            'price': 199.99,
            'license_type': 'lifetime_commercial_resale',
            'container_required': True,  # For batch automation
            'form_in_chat': True,  # Enable form-in-chat interface
            'ai_model_recommendation': 'claude',  # Recommend Claude first
            'form_fields': [
                {
                    'name': 'content_type',
                    'type': 'dropdown',
                    'label': 'Content Type',
                    'required': True,
                    'options': [
                        'Blog Post',
                        'Book Chapter',
                        'Mini Guide',
                        'One-Pager',
                        'Social Carousel',
                        'Email Sequence',
                        'Course Outline',
                        'Lead Magnet',
                        'Sales Letter',
                        'Product Description'
                    ]
                },
                {
                    'name': 'topic',
                    'type': 'text',
                    'label': 'Main Topic/Title',
                    'required': True,
                    'placeholder': 'What is your content about?'
                },
                {
                    'name': 'audience',
                    'type': 'text',
                    'label': 'Target Audience',
                    'required': True,
                    'placeholder': 'Who is this content for?'
                },
                {
                    'name': 'tone',
                    'type': 'dropdown',
                    'label': 'Voice Style',
                    'required': True,
                    'options': [
                        'Introspective',
                        'Motivational', 
                        'Journalistic',
                        'Conversational',
                        'Professional',
                        'Educational',
                        'Persuasive'
                    ]
                },
                {
                    'name': 'goal',
                    'type': 'text',
                    'label': 'Content Goal',
                    'required': False,
                    'placeholder': 'What should this content achieve?'
                },
                {
                    'name': 'seed_notes',
                    'type': 'textarea',
                    'label': 'Seed Notes/Ideas',
                    'required': False,
                    'placeholder': 'Any specific points, ideas, or direction you want included?'
                },
                {
                    'name': 'length',
                    'type': 'dropdown',
                    'label': 'Target Length',
                    'required': True,
                    'options': [
                        'Short (500-1000 words)',
                        'Medium (1000-2500 words)', 
                        'Long (2500-5000 words)',
                        'Extra Long (5000+ words)'
                    ]
                },
                {
                    'name': 'variation_count',
                    'type': 'dropdown',
                    'label': 'Number of Variations',
                    'required': True,
                    'options': [1, 2, 3, 4, 5],
                    'default': 3
                },
                {
                    'name': 'include_images',
                    'type': 'checkbox',
                    'label': 'Include Images',
                    'required': False,
                    'default': False
                },
                {
                    'name': 'image_count',
                    'type': 'dropdown',
                    'label': 'Number of Images',
                    'required': False,
                    'options': [1, 2, 3, 4, 5],
                    'default': 3,
                    'depends_on': 'include_images'
                },
                {
                    'name': 'export_formats',
                    'type': 'multi_select',
                    'label': 'Export Formats',
                    'required': True,
                    'options': [
                        'DOCX',
                        'PDF', 
                        'TXT',
                        'EPUB',
                        'Designrr HTML',
                        'KDP Ready'
                    ],
                    'default': ['DOCX', 'PDF']
                }
            ],
            'chat_prompts': [
                "Create a motivational blog post about overcoming procrastination for busy entrepreneurs",
                "Write a book chapter on mindfulness techniques for stressed professionals", 
                "Generate an email sequence for my course launch with nurturing tone",
                "Create a lead magnet guide about productivity hacks in conversational style",
                "Write product descriptions for my online course with persuasive tone"
            ],
            'batch_automation': {
                'supported': True,
                'description': 'Run 24/7 to create bulk content automatically',
                'example_jobs': [
                    'Generate 25 blog posts in productivity niche',
                    'Create book chapters for complete guide',
                    'Build content library for social media',
                    'Produce lead magnets for different audiences'
                ]
            },
            'ai_model_info': {
                'primary_recommendation': 'claude',
                'reasoning': 'Claude excels at creative, thoughtful, and personally engaging content. Perfect for introspective, motivational, and conversational tones.',
                'fallback': 'openai',
                'model_routing': True
            }
        }
    
    async def execute_firelane(self, form_data: Dict[str, Any], chat_context: str = "") -> Dict[str, Any]:
        """Execute FlameWriter content creation"""
        
        try:
            # Create content brief from form data
            brief = ContentBrief(
                brief_id=f"brief_{int(time.time())}",
                name=form_data.get('topic', 'Untitled Content'),
                content_type=form_data.get('content_type', 'blog_post').lower().replace(' ', '_'),
                topic=form_data.get('topic', ''),
                audience=form_data.get('audience', 'general audience'),
                tone=form_data.get('tone', 'professional').lower(),
                goal=form_data.get('goal', 'inform and engage readers'),
                seed_notes=form_data.get('seed_notes', ''),
                length=form_data.get('length', 'medium'),
                style_preferences={},
                successful_patterns=[],
                created_at=datetime.now()
            )
            
            # Get AI model recommendation
            model_rec = self.content_engine.recommend_best_model(
                brief.content_type, brief.tone, brief.audience
            )
            
            # Generate content variations
            variation_count = int(form_data.get('variation_count', 3))
            variations = await self.content_engine.generate_content_variations(brief, variation_count)
            
            if not variations:
                return {
                    'success': False,
                    'error': 'Failed to generate content variations',
                    'suggestion': 'Try adjusting your topic or seed notes'
                }
            
            # Fetch images if requested
            if form_data.get('include_images', False):
                image_count = int(form_data.get('image_count', 3))
                images = await self.image_manager.fetch_images(brief.topic, image_count)
                for variation in variations:
                    variation.images = images
            
            # Export content in requested formats
            export_formats = form_data.get('export_formats', ['DOCX', 'PDF'])
            export_results = {}
            
            for variation in variations:
                export_paths = await self.export_manager.export_content(variation, export_formats)
                export_results[variation.piece_id] = export_paths
            
            # Save brief for memory
            self._save_brief(brief)
            
            return {
                'success': True,
                'brief': asdict(brief),
                'variations_generated': len(variations),
                'model_recommendation': model_rec,
                'variations': [
                    {
                        'id': var.piece_id,
                        'title': var.title,
                        'word_count': var.word_count,
                        'quality_score': var.quality_score,
                        'read_time': var.estimated_read_time,
                        'preview': var.content[:200] + "..." if len(var.content) > 200 else var.content,
                        'export_paths': export_results.get(var.piece_id, {})
                    }
                    for var in variations
                ],
                'export_summary': {
                    'formats_created': export_formats,
                    'total_files': sum(len(paths) for paths in export_results.values()),
                    'file_locations': export_results
                },
                'content_stats': {
                    'average_word_count': sum(v.word_count for v in variations) // len(variations),
                    'average_quality_score': sum(v.quality_score for v in variations) / len(variations),
                    'best_variation': max(variations, key=lambda x: x.quality_score).piece_id
                },
                'next_actions': [
                    {'type': 'button', 'label': '📥 Download All Files', 'action': 'download_all'},
                    {'type': 'button', 'label': '🔄 Generate More Variations', 'action': 'generate_more'},
                    {'type': 'button', 'label': '💾 Save Brief Template', 'action': 'save_brief'},
                    {'type': 'button', 'label': '📊 View Quality Analysis', 'action': 'analyze_quality'}
                ]
            }
            
        except Exception as e:
            logger.error(f"FlameWriter execution failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'suggestion': 'Check your form inputs and try again'
            }
    
    def _save_brief(self, brief: ContentBrief):
        """Save content brief for memory system"""
        try:
            brief_path = self.briefs_dir / f"{brief.brief_id}.json"
            with open(brief_path, 'w', encoding='utf-8') as f:
                json.dump(asdict(brief), f, indent=2, default=str)
            logger.info(f"Saved content brief: {brief_path}")
        except Exception as e:
            logger.error(f"Failed to save brief: {e}")
    
    async def create_batch_job(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create batch automation job"""
        
        try:
            # Add to batch queue
            self.batch_engine.add_batch_job(config)
            
            return {
                'success': True,
                'message': 'Batch job queued successfully',
                'job_id': config.get('id', 'unknown'),
                'estimated_completion': f"{len(config.get('items', [])) * 5} minutes",
                'automation_status': 'Container automation will process this job continuously'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

# FireLane integration
def get_firelane_instance():
    """Get FlameWriter FireLane instance for CAT CHAT"""
    return FlameWriterFireLane()

# Export for CAT CHAT plugin system
__all__ = ['FlameWriterFireLane', 'get_firelane_instance']
