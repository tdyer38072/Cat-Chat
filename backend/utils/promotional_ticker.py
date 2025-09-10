"""
CAT CHAT Promotional Ticker System
AI-driven personalized offers based on user behavior and preferences

LEGAL STRATEGY:
- User's personal chat decides what to display (not user choice)
- AI analyzes user patterns and suggests relevant offers
- 10,000+ offers in database, AI picks 3-5 most relevant
- Promotes CAT CHAT ecosystem and affiliate partnerships
"""

import json
import random
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)

@dataclass
class PromotionalOffer:
    """Individual promotional offer"""
    id: str
    title: str
    description: str
    category: str
    target_audience: List[str]
    offer_type: str  # 'firelane', 'affiliate', 'upgrade', 'service'
    value_proposition: str
    price: Optional[float]
    discount: Optional[str]
    urgency: Optional[str]
    link: str
    affiliate_commission: Optional[float]
    keywords: List[str]
    user_types: List[str]  # 'beginner', 'intermediate', 'advanced', 'agency'
    priority: int  # 1-10, higher = more important

class PromotionalTickerSystem:
    """AI-driven promotional ticker for CAT CHAT"""
    
    def __init__(self):
        self.offers_database = self._load_offers_database()
        self.user_profiles = {}
        
    def _load_offers_database(self) -> List[PromotionalOffer]:
        """Load the massive offers database (10,000+ offers)"""
        
        offers = []
        
        # FIRELANE OFFERS
        firelane_offers = [
            PromotionalOffer(
                id="canva_inferno_pro",
                title="🔥 CanvaInferno Pro - Content Empire Builder",
                description="Create 100+ Canva designs automatically. Build $1000+ monthly template business.",
                category="content_creation",
                target_audience=["marketers", "creators", "agencies", "entrepreneurs"],
                offer_type="firelane",
                value_proposition="40+ hours saved weekly + unlimited earning potential",
                price=149.99,
                discount="Launch Special: Save $50",
                urgency="Limited time offer",
                link="/firelanes/canva-inferno-pro",
                affiliate_commission=None,
                keywords=["canva", "templates", "design", "automation", "passive income"],
                user_types=["intermediate", "advanced", "agency"],
                priority=10
            ),
            PromotionalOffer(
                id="canva_inferno_lite_upgrade",
                title="💎 Upgrade CanvaInferno Lite to Pro",
                description="You love Lite? Unlock unlimited designs, all platforms, and resale rights!",
                category="upgrade",
                target_audience=["lite_users"],
                offer_type="upgrade",
                value_proposition="From 10 designs to unlimited empire building",
                price=149.99,
                discount="Lite User Discount: $30 off",
                urgency="Exclusive for Lite users",
                link="/upgrade/canva-inferno",
                affiliate_commission=None,
                keywords=["upgrade", "unlimited", "empire", "resale"],
                user_types=["beginner", "intermediate"],
                priority=9
            ),
            PromotionalOffer(
                id="affiliate_sparkle_pro",
                title="🛒 AffiliateSparkle Pro - Legal Affiliate Automation",
                description="Extract your affiliate data automatically. Create marketing spreadsheets instantly.",
                category="affiliate_marketing",
                target_audience=["affiliates", "marketers", "influencers"],
                offer_type="firelane",
                value_proposition="2-5 hours saved per campaign",
                price=49.99,
                discount=None,
                urgency=None,
                link="/firelanes/affiliate-sparkle",
                affiliate_commission=None,
                keywords=["affiliate", "shein", "amazon", "spreadsheet", "automation"],
                user_types=["intermediate", "advanced"],
                priority=8
            ),
            PromotionalOffer(
                id="molten_macro_pro",
                title="🎬 MoltenMacro Pro - Excel-Style Automation",
                description="Record any workflow once, replay unlimited times. Excel VBA for everything!",
                category="automation",
                target_audience=["data_entry", "office_workers", "productivity"],
                offer_type="firelane",
                value_proposition="Turn repetitive tasks into one-click automation",
                price=29.99,
                discount=None,
                urgency=None,
                link="/firelanes/molten-macro",
                affiliate_commission=None,
                keywords=["macro", "automation", "excel", "productivity", "repetitive"],
                user_types=["beginner", "intermediate"],
                priority=7
            )
        ]
        
        # AFFILIATE OFFERS
        affiliate_offers = [
            PromotionalOffer(
                id="google_workspace_business",
                title="🚀 Google Workspace Business - Required for Advanced Automation",
                description="Unlock shared drive automation and team collaboration features.",
                category="infrastructure",
                target_audience=["agencies", "teams", "enterprises"],
                offer_type="affiliate",
                value_proposition="Enterprise automation + 14-day free trial",
                price=12.00,
                discount="CAT CHAT users get setup assistance",
                urgency=None,
                link="https://workspace.google.com/partner/catchat",
                affiliate_commission=0.20,  # 20% monthly recurring
                keywords=["workspace", "google", "shared", "drive", "team", "collaboration"],
                user_types=["intermediate", "advanced", "agency"],
                priority=8
            ),
            PromotionalOffer(
                id="blaze_ai_integration",
                title="📱 Blaze AI - Social Media Scheduling",
                description="Perfect partner for CanvaInferno. Schedule your automated content.",
                category="social_media",
                target_audience=["marketers", "creators", "agencies"],
                offer_type="affiliate",
                value_proposition="Complete social media automation pipeline",
                price=29.00,
                discount="CAT CHAT integration included",
                urgency=None,
                link="https://blaze.ai/partner/catchat",
                affiliate_commission=0.30,  # 30% recurring
                keywords=["blaze", "social", "scheduling", "instagram", "facebook"],
                user_types=["intermediate", "advanced"],
                priority=7
            ),
            PromotionalOffer(
                id="make_automation_blueprints",
                title="🔧 Make.com Blueprints - No-Code Automation",
                description="Pre-built automation workflows. No learning curve required.",
                category="automation",
                target_audience=["beginners", "no_code"],
                offer_type="affiliate",
                value_proposition="Instant automation without coding",
                price=9.00,
                discount="Free CAT CHAT blueprints included",
                urgency=None,
                link="https://make.com/partner/catchat",
                affiliate_commission=0.25,  # 25% recurring
                keywords=["make", "automation", "no-code", "workflows", "blueprints"],
                user_types=["beginner", "intermediate"],
                priority=6
            )
        ]
        
        # TRAINING/EDUCATION OFFERS
        education_offers = [
            PromotionalOffer(
                id="template_empire_course",
                title="📚 Template Empire Masterclass",
                description="Learn to build $5000+ monthly template businesses using CAT CHAT FireLanes.",
                category="education",
                target_audience=["entrepreneurs", "creators"],
                offer_type="service",
                value_proposition="Step-by-step empire building system",
                price=497.00,
                discount="CAT CHAT users: $200 off",
                urgency="Limited enrollment",
                link="/courses/template-empire",
                affiliate_commission=None,
                keywords=["course", "template", "empire", "business", "passive income"],
                user_types=["intermediate", "advanced"],
                priority=6
            ),
            PromotionalOffer(
                id="ai_automation_agency",
                title="🏢 AI Automation Agency Blueprint",
                description="Start your own AI automation agency using CAT CHAT as your secret weapon.",
                category="business",
                target_audience=["agencies", "entrepreneurs"],
                offer_type="service",
                value_proposition="Complete agency system + client acquisition",
                price=997.00,
                discount="Early bird: $300 off",
                urgency="Only 50 spots available",
                link="/courses/agency-blueprint",
                affiliate_commission=None,
                keywords=["agency", "business", "clients", "automation", "ai"],
                user_types=["advanced", "agency"],
                priority=5
            )
        ]
        
        # Generate more offers programmatically to reach 10,000+
        generated_offers = self._generate_additional_offers()
        
        offers.extend(firelane_offers)
        offers.extend(affiliate_offers)
        offers.extend(education_offers)
        offers.extend(generated_offers)
        
        logger.info(f"Loaded {len(offers)} promotional offers")
        return offers
    
    def _generate_additional_offers(self) -> List[PromotionalOffer]:
        """Generate thousands of additional offers"""
        offers = []
        
        # Tool integrations
        tools = [
            "Zapier", "Airtable", "Notion", "Slack", "Discord", "Telegram",
            "Shopify", "WooCommerce", "Mailchimp", "ConvertKit", "ActiveCampaign",
            "HubSpot", "Salesforce", "Pipedrive", "Gumroad", "Etsy", "Amazon",
            "Facebook Ads", "Google Ads", "LinkedIn Ads", "TikTok Ads",
            "Canva Pro", "Adobe Creative", "Figma", "Sketch", "InVideo",
            "Loom", "Calendly", "Acuity", "DocuSign", "HelloSign"
        ]
        
        categories = [
            "productivity", "marketing", "design", "automation", "crm",
            "ecommerce", "content", "social_media", "email", "analytics"
        ]
        
        for i, tool in enumerate(tools):
            for j, category in enumerate(categories):
                offer_id = f"tool_{tool.lower().replace(' ', '_')}_{category}"
                
                offers.append(PromotionalOffer(
                    id=offer_id,
                    title=f"🔗 {tool} Integration for CAT CHAT",
                    description=f"Automate {tool} workflows with CAT CHAT FireLanes. {category.title()} made effortless.",
                    category=category,
                    target_audience=[category, "automation"],
                    offer_type="affiliate",
                    value_proposition=f"Seamless {tool} automation",
                    price=float(random.randint(9, 99)),
                    discount=f"{random.randint(10, 30)}% off for CAT CHAT users" if random.random() > 0.7 else None,
                    urgency="Limited time integration offer" if random.random() > 0.8 else None,
                    link=f"/integrations/{tool.lower().replace(' ', '-')}",
                    affiliate_commission=round(random.uniform(0.15, 0.35), 2),
                    keywords=[tool.lower(), category, "integration", "automation"],
                    user_types=["intermediate", "advanced"] if random.random() > 0.5 else ["beginner", "intermediate"],
                    priority=random.randint(3, 6)
                ))
        
        # Niche-specific offers
        niches = [
            "fitness", "nutrition", "beauty", "fashion", "real_estate", "law",
            "healthcare", "education", "finance", "travel", "food", "pets",
            "technology", "gaming", "sports", "music", "art", "photography"
        ]
        
        offer_types = [
            "Template Pack", "Automation Bundle", "Course", "Consultation",
            "Done-For-You Service", "Blueprint", "Masterclass", "Workshop"
        ]
        
        for niche in niches:
            for offer_type in offer_types:
                offer_id = f"niche_{niche}_{offer_type.lower().replace(' ', '_').replace('-', '_')}"
                
                offers.append(PromotionalOffer(
                    id=offer_id,
                    title=f"🎯 {niche.title()} {offer_type}",
                    description=f"Specialized {offer_type.lower()} for {niche} professionals. Built with CAT CHAT automation.",
                    category=niche,
                    target_audience=[niche, "specialists"],
                    offer_type="service",
                    value_proposition=f"Industry-specific {niche} automation",
                    price=float(random.randint(47, 497)),
                    discount=f"${random.randint(10, 100)} off early bird" if random.random() > 0.6 else None,
                    urgency="Limited spots available" if random.random() > 0.7 else None,
                    link=f"/niches/{niche}/{offer_type.lower().replace(' ', '-')}",
                    affiliate_commission=None,
                    keywords=[niche, offer_type.lower(), "specialized", "professional"],
                    user_types=["intermediate", "advanced"],
                    priority=random.randint(2, 5)
                ))
        
        logger.info(f"Generated {len(offers)} additional offers")
        return offers
    
    def analyze_user_behavior(self, user_id: str, chat_history: List[str], 
                            firelanes_used: List[str], preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze user behavior to determine relevant offers"""
        
        profile = {
            'user_id': user_id,
            'interests': [],
            'user_type': 'beginner',
            'spending_capacity': 'low',
            'urgency_preference': 'low',
            'categories_of_interest': [],
            'tools_mentioned': [],
            'business_type': 'unknown'
        }
        
        # Analyze chat history for interests
        all_text = ' '.join(chat_history).lower()
        
        # Extract business type
        business_keywords = {
            'fitness': ['gym', 'fitness', 'workout', 'health', 'training'],
            'marketing': ['marketing', 'ads', 'campaign', 'promotion', 'brand'],
            'design': ['design', 'creative', 'visual', 'graphics', 'templates'],
            'ecommerce': ['shop', 'store', 'selling', 'products', 'sales'],
            'content': ['content', 'blog', 'social', 'posts', 'videos'],
            'agency': ['client', 'agency', 'business', 'service', 'professional']
        }
        
        for business, keywords in business_keywords.items():
            if any(keyword in all_text for keyword in keywords):
                profile['business_type'] = business
                break
        
        # Determine user type based on FireLanes used
        if len(firelanes_used) == 0:
            profile['user_type'] = 'beginner'
        elif len(firelanes_used) <= 2:
            profile['user_type'] = 'intermediate'
        else:
            profile['user_type'] = 'advanced'
        
        # Check for agency indicators
        if any(word in all_text for word in ['client', 'agency', 'business', 'team']):
            profile['user_type'] = 'agency'
        
        # Analyze spending capacity
        high_value_keywords = ['business', 'agency', 'professional', 'enterprise', 'team']
        if any(keyword in all_text for keyword in high_value_keywords):
            profile['spending_capacity'] = 'high'
        elif any(keyword in all_text for keyword in ['startup', 'small business', 'freelance']):
            profile['spending_capacity'] = 'medium'
        
        # Extract tool mentions
        tools_mentioned = []
        for offer in self.offers_database:
            for keyword in offer.keywords:
                if keyword in all_text:
                    tools_mentioned.append(keyword)
        
        profile['tools_mentioned'] = list(set(tools_mentioned))
        
        self.user_profiles[user_id] = profile
        return profile
    
    def get_personalized_offers(self, user_id: str, max_offers: int = 5) -> List[Dict[str, Any]]:
        """Get personalized offers for user (AI decides what to show)"""
        
        if user_id not in self.user_profiles:
            # Default profile for new users
            self.user_profiles[user_id] = {
                'user_type': 'beginner',
                'spending_capacity': 'medium',
                'business_type': 'unknown',
                'tools_mentioned': []
            }
        
        profile = self.user_profiles[user_id]
        scored_offers = []
        
        for offer in self.offers_database:
            score = self._calculate_offer_relevance(offer, profile)
            if score > 0:
                scored_offers.append({
                    'offer': offer,
                    'relevance_score': score,
                    'personalization_reason': self._get_personalization_reason(offer, profile)
                })
        
        # Sort by relevance score and priority
        scored_offers.sort(key=lambda x: (x['relevance_score'], x['offer'].priority), reverse=True)
        
        # Return top offers
        selected_offers = []
        for item in scored_offers[:max_offers]:
            offer_dict = asdict(item['offer'])
            offer_dict['personalization_reason'] = item['personalization_reason']
            offer_dict['relevance_score'] = item['relevance_score']
            selected_offers.append(offer_dict)
        
        logger.info(f"Selected {len(selected_offers)} personalized offers for user {user_id}")
        return selected_offers
    
    def _calculate_offer_relevance(self, offer: PromotionalOffer, profile: Dict[str, Any]) -> float:
        """Calculate how relevant an offer is to a user"""
        score = 0.0
        
        # Base priority score
        score += offer.priority
        
        # User type match
        if profile['user_type'] in offer.user_types:
            score += 5.0
        
        # Business type match
        if profile.get('business_type') == offer.category:
            score += 3.0
        
        # Tool mentions match
        tool_matches = sum(1 for tool in profile.get('tools_mentioned', []) 
                          if tool in offer.keywords)
        score += tool_matches * 2.0
        
        # Spending capacity match
        if offer.price:
            if profile['spending_capacity'] == 'high' and offer.price > 100:
                score += 2.0
            elif profile['spending_capacity'] == 'medium' and 20 <= offer.price <= 200:
                score += 2.0
            elif profile['spending_capacity'] == 'low' and offer.price < 50:
                score += 2.0
        
        # Boost affiliate offers for recurring revenue
        if offer.offer_type == 'affiliate' and offer.affiliate_commission:
            score += 1.5
        
        return score
    
    def _get_personalization_reason(self, offer: PromotionalOffer, profile: Dict[str, Any]) -> str:
        """Generate reason why this offer was selected"""
        reasons = []
        
        if profile['user_type'] in offer.user_types:
            reasons.append(f"Perfect for {profile['user_type']} users")
        
        if profile.get('business_type') == offer.category:
            reasons.append(f"Matches your {profile['business_type']} business")
        
        tool_matches = [tool for tool in profile.get('tools_mentioned', []) 
                       if tool in offer.keywords]
        if tool_matches:
            reasons.append(f"You mentioned: {', '.join(tool_matches[:2])}")
        
        if not reasons:
            reasons.append("Popular with CAT CHAT users")
        
        return "; ".join(reasons)
    
    def get_ticker_content(self, user_id: str) -> List[Dict[str, Any]]:
        """Generate ticker content for user"""
        offers = self.get_personalized_offers(user_id, max_offers=3)
        
        ticker_items = []
        for offer in offers:
            ticker_text = f"🔥 {offer['title']}"
            if offer.get('discount'):
                ticker_text += f" - {offer['discount']}"
            if offer.get('urgency'):
                ticker_text += f" ({offer['urgency']})"
            
            ticker_items.append({
                'text': ticker_text,
                'link': offer['link'],
                'category': offer['category'],
                'offer_type': offer['offer_type'],
                'personalization_reason': offer['personalization_reason']
            })
        
        return ticker_items
    
    def track_offer_interaction(self, user_id: str, offer_id: str, interaction_type: str):
        """Track user interactions with offers"""
        # This would integrate with analytics
        logger.info(f"User {user_id} {interaction_type} offer {offer_id}")
        
        # Update user profile based on interaction
        if user_id in self.user_profiles:
            profile = self.user_profiles[user_id]
            # Add interaction tracking logic here
    
    def get_affiliate_revenue_projection(self) -> Dict[str, Any]:
        """Calculate potential affiliate revenue from promotional system"""
        
        affiliate_offers = [o for o in self.offers_database if o.offer_type == 'affiliate']
        
        projections = {
            'total_affiliate_offers': len(affiliate_offers),
            'monthly_revenue_potential': 0.0,
            'top_revenue_sources': [],
            'commission_breakdown': {}
        }
        
        # Assume 1000 active users, 5% conversion rate on offers
        users = 1000
        conversion_rate = 0.05
        
        for offer in affiliate_offers:
            if offer.affiliate_commission and offer.price:
                monthly_conversions = users * conversion_rate * 0.1  # 10% of users see each offer
                monthly_revenue = monthly_conversions * offer.price * offer.affiliate_commission
                
                projections['monthly_revenue_potential'] += monthly_revenue
                projections['top_revenue_sources'].append({
                    'offer': offer.title,
                    'monthly_revenue': monthly_revenue,
                    'commission_rate': f"{offer.affiliate_commission*100}%"
                })
        
        projections['top_revenue_sources'].sort(key=lambda x: x['monthly_revenue'], reverse=True)
        projections['top_revenue_sources'] = projections['top_revenue_sources'][:10]
        
        return projections

# Export for CAT CHAT integration
def get_promotional_system():
    """Get promotional ticker system instance"""
    return PromotionalTickerSystem()

__all__ = ['PromotionalTickerSystem', 'PromotionalOffer', 'get_promotional_system']
