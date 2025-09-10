"""
CanvaInferno Lite - The Gateway Drug to Content Empire
FREE with CAT CHAT - Limited but mind-blowing automation to hook users

LITE LIMITATIONS:
- Maximum 10 designs per session
- Instagram posts only (no TikTok, LinkedIn, etc.)
- Basic brand colors (3 colors max)
- No resale bundle generation
- No memory/brief saving
- No 24/7 container operation
- Single platform only

UPGRADE PATH:
- Show "CanvaInferno Pro unlocks 100+ designs, all platforms, resale rights"
- Display revenue potential they're missing
- One-click upgrade to full version

AFFILIATE INTEGRATIONS:
- Google Workspace required for shared drive automation
- Affiliate commission on workspace subscriptions
- Essential for agency-level automation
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

# Core automation (simplified for Lite)
from playwright.async_api import async_playwright

logger = logging.getLogger(__name__)

@dataclass
class LiteDesign:
    """Simplified design for Lite version"""
    design_id: str
    title: str
    canva_url: str
    platform: str = 'instagram'  # Lite only supports Instagram
    created_at: datetime = None

class CanvaInfernoLiteFireLane:
    """The Gateway Drug - Free Lite Version"""
    
    def __init__(self):
        self.lane_info = {
            'id': 'canva_inferno_lite',
            'name': 'CanvaInferno Lite',
            'price': 0.00,  # FREE!
            'license': 'personal_use_only',
            'category': 'content_creation',
            'description': 'Get a taste of content empire building - Free Instagram automation (Limited)',
            'limitations': [
                '🔒 Maximum 10 designs per session',
                '📱 Instagram posts only',
                '🎨 Basic brand colors (3 max)',
                '❌ No resale bundle generation',
                '❌ No memory/brief saving',
                '❌ No multi-platform support',
                '❌ No 24/7 automation'
            ],
            'upgrade_benefits': [
                '🚀 100+ designs per session',
                '📱 All platforms (TikTok, LinkedIn, Facebook, YouTube)',
                '🎨 Full brand intelligence',
                '💰 Resale bundle generation ($1000+ monthly potential)',
                '🧠 Memory system for instant reuse',
                '⏰ 24/7 container automation',
                '🔗 Blaze AI integration',
                '📊 Advanced analytics'
            ]
        }
        
        self.output_dir = Path("output/canva_lite")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Lite session limits
        self.max_designs = 10
        self.session_count = 0
    
    def get_firelane_config(self) -> Dict[str, Any]:
        """Get Lite FireLane configuration - Hook them with free power!"""
        return {
            'lane_id': 'canva_inferno_lite',
            'name': 'CanvaInferno Lite',
            'description': 'FREE Instagram automation - Get a taste of content empire building!',
            'category': 'Content Creation',
            'price': 0.00,
            'license_type': 'personal_use_only',
            'container_required': False,  # Lite runs locally only
            'chat_driven': True,
            'form_fields': [],  # Pure chat like Pro version
            'limitations_notice': {
                'title': '🔥 CanvaInferno Lite - FREE Taste of Empire Building',
                'content': [
                    '✨ Experience the magic of chat-driven Canva automation',
                    '📱 Create up to 10 Instagram posts automatically',
                    '🎨 Apply basic brand colors and messaging',
                    '🚀 See how conversations become content',
                    '',
                    '🔒 LITE LIMITATIONS:',
                    '• Maximum 10 designs per session',
                    '• Instagram posts only (no TikTok, LinkedIn, etc.)',
                    '• Basic brand application (3 colors max)',
                    '• No resale bundle generation',
                    '• No memory system for reuse',
                    '',
                    '💎 UPGRADE TO PRO FOR:',
                    '• Unlimited designs (100+ per session)',
                    '• All platforms + video templates',
                    '• Template empire building ($1000+ monthly potential)',
                    '• Memory system + 24/7 automation',
                    '• Commercial resale rights'
                ]
            },
            'chat_prompts': [
                "Create 10 Instagram posts for my coffee shop",
                "Make 5 fitness motivation posts with blue and orange colors",
                "Generate Instagram content for my bakery business",
                "Create 8 motivational quotes for my coaching brand",
                "Make Instagram posts for my photography business"
            ],
            'upgrade_triggers': [
                'When user hits 10 design limit',
                'When user asks for other platforms',
                'When user asks about resale/bundles',
                'When user wants to save briefs',
                'When user requests video templates'
            ]
        }
    
    async def execute_firelane(self, form_data: Dict[str, Any], chat_context: str = "") -> Dict[str, Any]:
        """Execute Lite version - Hook them with limited power!"""
        
        if not chat_context:
            return {
                'success': False,
                'error': 'CanvaInferno Lite is chat-driven. Describe what Instagram content you want to create.',
                'suggestions': [
                    "Try: 'Create 10 Instagram posts for my restaurant'",
                    "Or: 'Make fitness motivation posts with my brand colors'",
                    "Or: 'Generate content for my small business'"
                ]
            }
        
        # Check if user is trying to exceed limits
        if self._check_upgrade_triggers(chat_context):
            return self._show_upgrade_opportunity(chat_context)
        
        try:
            # Parse chat for basic campaign info
            lite_brief = self._parse_lite_instructions(chat_context)
            
            if not lite_brief:
                return self._request_lite_details(chat_context)
            
            # Generate limited content
            design_count = min(lite_brief.get('design_count', 10), self.max_designs)
            
            return {
                'success': True,
                'action': 'start_lite_automation',
                'lite_brief': lite_brief,
                'design_count': design_count,
                'limitations_applied': {
                    'max_designs': self.max_designs,
                    'platforms': ['instagram'],
                    'colors_limit': 3,
                    'no_resale': True,
                    'no_memory': True
                },
                'instructions': [
                    f"🔥 CanvaInferno Lite Activated! (FREE Version)",
                    f"📱 Creating {design_count} Instagram designs",
                    f"🎨 Brand: {lite_brief.get('brand_name', 'Your Brand')}",
                    f"⚡ Estimated time: {design_count} minutes",
                    "",
                    "🔒 LITE LIMITATIONS IN EFFECT:",
                    f"• Maximum {self.max_designs} designs per session",
                    "• Instagram posts only",
                    "• Basic brand application",
                    "• No resale bundle generation",
                    "",
                    "💎 Want 100+ designs across all platforms?",
                    "💰 Want to build template empires for passive income?",
                    "🚀 Upgrade to CanvaInferno Pro for unlimited power!"
                ],
                'upgrade_cta': {
                    'headline': '🚀 Ready for the Full Empire?',
                    'description': 'CanvaInferno Pro unlocks unlimited designs, all platforms, resale rights, and $1000+ monthly potential',
                    'price': '$149.99 (One-time, lifetime)',
                    'savings': 'Save 40+ hours weekly + unlimited earning potential'
                },
                'next_actions': [
                    {'type': 'button', 'label': '🔥 Start Lite Automation', 'action': 'begin_lite_automation'},
                    {'type': 'button', 'label': '💎 Upgrade to Pro Now', 'action': 'upgrade_to_pro'},
                    {'type': 'button', 'label': '❌ Cancel', 'action': 'cancel_automation'}
                ]
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'upgrade_hint': 'CanvaInferno Pro has advanced error handling and 24/7 support!'
            }
    
    def _check_upgrade_triggers(self, chat_context: str) -> bool:
        """Check if user is asking for Pro features"""
        upgrade_keywords = [
            # Platform requests
            'tiktok', 'linkedin', 'facebook', 'youtube', 'pinterest',
            # Volume requests  
            '20', '30', '50', '100', 'unlimited', 'bulk',
            # Business features
            'resell', 'resale', 'gumroad', 'etsy', 'bundle', 'sell',
            'agency', 'client', 'business', 'commercial',
            # Advanced features
            'video', 'animation', 'memory', 'save', 'reuse',
            'container', '24/7', 'automation', 'schedule'
        ]
        
        chat_lower = chat_context.lower()
        return any(keyword in chat_lower for keyword in upgrade_keywords)
    
    def _show_upgrade_opportunity(self, chat_context: str) -> Dict[str, Any]:
        """Show compelling upgrade when user hits limitations"""
        
        # Identify what they're asking for
        requested_feature = "advanced features"
        if 'tiktok' in chat_context.lower() or 'video' in chat_context.lower():
            requested_feature = "TikTok and video templates"
        elif any(num in chat_context for num in ['20', '30', '50', '100']):
            requested_feature = "bulk design creation (100+ designs)"
        elif 'resell' in chat_context.lower() or 'sell' in chat_context.lower():
            requested_feature = "template resale and bundle generation"
        elif 'client' in chat_context.lower() or 'agency' in chat_context.lower():
            requested_feature = "agency and client management tools"
        
        return {
            'success': True,
            'action': 'upgrade_required',
            'message': f"🚀 You're ready for CanvaInferno Pro!",
            'requested_feature': requested_feature,
            'instructions': [
                f"💎 You asked for: {requested_feature}",
                f"🔒 CanvaInferno Lite is limited to 10 Instagram posts",
                "",
                "🔥 CanvaInferno Pro unlocks:",
                "• Unlimited designs (100+ per session)",
                "• All platforms (TikTok, LinkedIn, Facebook, YouTube)",
                "• Video template creation",
                "• Template resale bundles ($1000+ monthly potential)",
                "• Memory system for instant reuse",
                "• 24/7 container automation",
                "• Commercial licensing included",
                "",
                "💰 ROI: Pay once ($149.99), earn $1000+ monthly",
                "⏰ Time Savings: 40+ hours per week",
                "🚀 Empire Building: Unlimited passive income potential"
            ],
            'upgrade_offer': {
                'headline': '🔥 Upgrade to CanvaInferno Pro',
                'price': '$149.99',
                'license': 'Lifetime + Commercial Rights',
                'guarantee': '30-day money-back guarantee',
                'bonuses': [
                    '🎁 Google Workspace setup guide',
                    '🎁 Template empire business course',
                    '🎁 Gumroad optimization templates',
                    '🎁 Blaze AI integration guide'
                ]
            },
            'comparison': {
                'lite': {
                    'designs': '10 max',
                    'platforms': 'Instagram only',
                    'resale': 'Not allowed',
                    'memory': 'None',
                    'automation': 'Manual only',
                    'support': 'Community'
                },
                'pro': {
                    'designs': 'Unlimited (100+)',
                    'platforms': 'All platforms + video',
                    'resale': 'Full commercial rights',
                    'memory': 'Advanced brief saving',
                    'automation': '24/7 containers',
                    'support': 'Priority + dedicated'
                }
            },
            'next_actions': [
                {'type': 'button', 'label': '💎 Upgrade to Pro ($149.99)', 'action': 'purchase_pro'},
                {'type': 'button', 'label': '📧 Get Upgrade Email Reminder', 'action': 'email_reminder'},
                {'type': 'button', 'label': '🔙 Continue with Lite (10 designs)', 'action': 'continue_lite'},
                {'type': 'button', 'label': '📋 View Full Pro Features', 'action': 'view_pro_features'}
            ]
        }
    
    def _parse_lite_instructions(self, chat_context: str) -> Optional[Dict[str, Any]]:
        """Parse chat for Lite version (simplified)"""
        
        # Simple keyword extraction for Lite
        brand_name = "Your Brand"
        design_count = 10  # Max for Lite
        
        # Extract brand name if mentioned
        if "my " in chat_context.lower():
            # Simple extraction: "my coffee shop" -> "Coffee Shop"
            words = chat_context.lower().split("my ")
            if len(words) > 1:
                brand_words = words[1].split()[:3]  # Take first 3 words after "my"
                brand_name = " ".join(brand_words).title()
        
        # Extract design count (capped at 10)
        import re
        numbers = re.findall(r'\b(\d+)\b', chat_context)
        if numbers:
            requested_count = int(numbers[0])
            if requested_count > 10:
                design_count = 10  # Cap at Lite limit
            else:
                design_count = min(requested_count, 10)
        
        # Basic color extraction
        colors = ['#3B82F6', '#EF4444', '#10B981']  # Default blue, red, green
        color_words = ['blue', 'red', 'green', 'orange', 'purple', 'pink', 'yellow']
        for color in color_words:
            if color in chat_context.lower():
                color_map = {
                    'blue': '#3B82F6',
                    'red': '#EF4444', 
                    'green': '#10B981',
                    'orange': '#F59E0B',
                    'purple': '#8B5CF6',
                    'pink': '#EC4899',
                    'yellow': '#EAB308'
                }
                colors[0] = color_map.get(color, colors[0])
                break
        
        return {
            'brand_name': brand_name,
            'design_count': design_count,
            'colors': colors[:3],  # Lite limit: 3 colors max
            'platform': 'instagram',  # Lite only
            'tone': 'professional',  # Default
            'category': 'business'  # Default
        }
    
    def _request_lite_details(self, chat_context: str) -> Dict[str, Any]:
        """Request more details for Lite automation"""
        return {
            'success': True,
            'action': 'request_lite_details',
            'message': "🔥 CanvaInferno Lite is ready! Just need a few quick details:",
            'questions': [
                "What's your business/brand name?",
                "How many Instagram posts do you want? (Max 10 for Lite)",
                "Any specific colors for your brand?",
                "What's your business type? (restaurant, fitness, etc.)"
            ],
            'lite_reminder': {
                'title': '💡 Remember: This is the FREE Lite version',
                'limitations': [
                    '• Maximum 10 Instagram posts',
                    '• Basic brand application only',
                    '• No resale or commercial use',
                    '• No memory/saving features'
                ],
                'upgrade_hint': 'Want unlimited designs across all platforms? Upgrade to Pro!'
            },
            'examples': [
                "Example: 'Create 10 Instagram posts for my coffee shop with blue and brown colors'",
                "Example: 'Make 5 fitness posts for my gym with motivational tone'"
            ]
        }
    
    async def run_lite_automation(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Run simplified Lite automation"""
        
        lite_brief = config['lite_brief']
        design_count = min(config['design_count'], self.max_designs)
        
        results = {
            'success': True,
            'designs_created': [],
            'lite_limitations_hit': [],
            'upgrade_opportunities': [],
            'total_time': 0
        }
        
        try:
            # Simplified automation for Lite
            start_time = time.time()
            
            # Simulate creating designs (in real version, would use actual Canva automation)
            for i in range(design_count):
                design = LiteDesign(
                    design_id=f"lite_{int(time.time())}_{i}",
                    title=f"{lite_brief['brand_name']} Post {i+1}",
                    canva_url=f"https://canva.com/design/lite_demo_{i}",
                    platform='instagram',
                    created_at=datetime.now()
                )
                
                results['designs_created'].append(asdict(design))
                
                # Add small delay to simulate real automation
                await asyncio.sleep(0.5)
            
            results['total_time'] = time.time() - start_time
            
            # Show what they're missing with Pro
            results['upgrade_opportunities'] = [
                f"💰 Pro could create {design_count * 10}+ designs in the same time",
                f"📱 Pro supports TikTok, LinkedIn, Facebook, YouTube (not just Instagram)",
                f"💎 Pro generates resale bundles worth $50-200 each",
                f"🧠 Pro remembers this brief for instant future use",
                f"⏰ Pro can run 24/7 while you sleep"
            ]
            
            # Track limitations hit
            results['lite_limitations_hit'] = [
                f"Hit {self.max_designs} design limit",
                "Instagram-only platform restriction",
                "No resale bundle generation",
                "No memory/brief saving"
            ]
            
        except Exception as e:
            results['success'] = False
            results['error'] = str(e)
            results['upgrade_hint'] = "Pro version has advanced error handling!"
        
        return results
    
    def generate_lite_output(self, results: Dict[str, Any]) -> str:
        """Generate Lite output with upgrade hooks"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"canva_lite_demo_{timestamp}.txt"
        filepath = self.output_dir / filename
        
        output_content = f"""
🔥 CanvaInferno Lite - Demo Results
==================================

📊 LITE SESSION SUMMARY:
• Designs Created: {len(results['designs_created'])}
• Platform: Instagram Only
• Time Taken: {results['total_time']:.1f} seconds
• Cost: FREE!

📱 YOUR INSTAGRAM DESIGNS:
"""
        
        for i, design in enumerate(results['designs_created'], 1):
            output_content += f"{i}. {design['title']}\n   URL: {design['canva_url']}\n\n"
        
        output_content += f"""

🔒 LITE LIMITATIONS YOU HIT:
"""
        for limitation in results['lite_limitations_hit']:
            output_content += f"• {limitation}\n"
        
        output_content += f"""

💎 WHAT PRO COULD DO FOR YOU:
"""
        for opportunity in results['upgrade_opportunities']:
            output_content += f"• {opportunity}\n"
        
        output_content += f"""

🚀 READY TO UNLOCK THE FULL EMPIRE?

CanvaInferno Pro ($149.99 one-time):
✅ Unlimited designs (100+ per session)
✅ All platforms (TikTok, LinkedIn, Facebook, YouTube)
✅ Video template creation
✅ Template resale bundles ($1000+ monthly potential)
✅ Memory system for instant reuse
✅ 24/7 container automation
✅ Commercial licensing included
✅ Google Workspace integration
✅ Blaze AI scheduling integration

💰 ROI CALCULATOR:
• Pay once: $149.99
• Save weekly: 40+ hours ($2000+ value at $50/hour)
• Earn monthly: $1000-5000 from template sales
• Break even: Within first month
• Lifetime value: $50,000+ potential

🎁 UPGRADE BONUSES:
• Google Workspace affiliate setup guide
• Template empire business course ($497 value)
• Gumroad optimization templates ($197 value)
• Blaze AI integration guide ($297 value)
• Priority support and updates

📧 Want upgrade reminders? Email: support@catchat.com
🚀 Ready to upgrade? Visit: catchat.com/upgrade-canvainferno

---
CanvaInferno Lite Demo - Taste the Power, Crave the Empire!
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(output_content)
        
        return str(filepath)

# Integration with main system
def get_lite_firelane_instance():
    """Get CanvaInferno Lite FireLane instance"""
    return CanvaInfernoLiteFireLane()

# Google Workspace Affiliate Integration
class GoogleWorkspaceAffiliate:
    """Handle Google Workspace affiliate revenue stream"""
    
    def __init__(self):
        self.affiliate_link = "https://workspace.google.com/partner/catchat"
        self.commission_rate = 0.20  # 20% monthly commission
        
    def check_workspace_requirement(self, automation_type: str) -> Dict[str, Any]:
        """Check if Google Workspace is required"""
        
        workspace_required = [
            'bulk_file_automation',
            'shared_drive_operations', 
            'team_collaboration',
            'agency_client_management',
            'enterprise_automation'
        ]
        
        if automation_type in workspace_required:
            return {
                'required': True,
                'reason': 'Shared drive automation requires Google Workspace Business plan',
                'affiliate_link': self.affiliate_link,
                'monthly_value': '$12-18 per user',
                'catchat_commission': f"{self.commission_rate*100}% monthly recurring"
            }
        
        return {'required': False}
    
    def generate_workspace_upgrade_offer(self) -> Dict[str, Any]:
        """Generate Google Workspace upgrade offer"""
        return {
            'headline': '🚀 Unlock Enterprise Automation',
            'description': 'Advanced CAT CHAT automation requires Google Workspace for shared drive operations',
            'benefits': [
                '📁 Shared drive automation for teams',
                '🔒 Enterprise security and compliance',
                '📊 Advanced collaboration features',
                '⚡ Faster automation performance',
                '👥 Multi-user automation support'
            ],
            'pricing': {
                'business_starter': '$6/user/month',
                'business_standard': '$12/user/month', 
                'business_plus': '$18/user/month'
            },
            'affiliate_link': self.affiliate_link,
            'catchat_discount': '14-day free trial + setup assistance'
        }

# Export for CAT CHAT system
__all__ = ['CanvaInfernoLiteFireLane', 'GoogleWorkspaceAffiliate', 'get_lite_firelane_instance']
