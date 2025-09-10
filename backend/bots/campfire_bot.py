# === campfire_bot.py ===
# 📁 Location: backend/bots/
# 🔍 Purpose: Community thread manager and engagement bot for Campfire integration
# =====================================================

"""
CampfireBot - Community Thread Manager
Handles:
- Forum scanning and thread discovery
- Community engagement scheduling
- Thread creation and response management
- Embedded community browsing within CAT CHAT
- User interaction tracking and recommendations
"""

import os
import json
import logging
import requests
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path
import hashlib
import re
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class CommunityThread:
    """Represents a community thread"""
    id: str
    title: str
    url: str
    author: str
    created_at: datetime
    updated_at: datetime
    replies_count: int
    category: str
    tags: List[str]
    summary: str
    relevance_score: float
    engagement_level: str  # low, medium, high
    content_preview: str

@dataclass
class UserEngagement:
    """Tracks user engagement patterns"""
    user_id: str
    interests: List[str]
    engagement_history: List[str]
    preferred_categories: List[str]
    last_activity: datetime
    engagement_score: int

class CampfireBot:
    """Community integration and thread management bot"""
    
    def __init__(self):
        self.bot_name = "CampfireBot"
        self.api_base = os.getenv("CAMPFIRE_API_URL", "https://api.campfire.community")
        self.api_key = os.getenv("CAMPFIRE_API_KEY")
        
        # Data storage
        self.threads_cache = {}
        self.user_profiles = {}
        self.engagement_queue = []
        
        # Configuration
        self.scan_interval = 300  # 5 minutes
        self.max_threads_cache = 1000
        self.relevance_threshold = 0.6
        
        # Categories for organization
        self.categories = {
            "ai_ml": ["AI", "machine learning", "neural networks", "LLM", "GPT", "Claude"],
            "programming": ["Python", "JavaScript", "React", "coding", "development"],
            "startup": ["startup", "business", "entrepreneurship", "funding"],
            "tech_news": ["technology", "news", "updates", "releases"],
            "community": ["introductions", "events", "meetups", "networking"],
            "tutorials": ["tutorial", "how-to", "guide", "learning"],
            "feedback": ["feedback", "suggestions", "feature request"]
        }
        
        logger.info("CampfireBot initialized")
    
    async def process_command(self, command: str, payload: Dict) -> Dict:
        """Main command processor"""
        try:
            if command == "scan_community":
                return await self.scan_community_threads(payload)
            elif command == "get_threads":
                return await self.get_relevant_threads(payload)
            elif command == "create_thread":
                return await self.create_community_thread(payload)
            elif command == "reply_to_thread":
                return await self.reply_to_thread(payload)
            elif command == "get_user_feed":
                return await self.get_personalized_feed(payload)
            elif command == "search_community":
                return await self.search_community(payload)
            elif command == "schedule_engagement":
                return await self.schedule_engagement(payload)
            elif command == "get_trending":
                return await self.get_trending_threads(payload)
            elif command == "browse_embedded":
                return await self.get_embedded_browser_data(payload)
            else:
                return await self.handle_general_query(payload)
                
        except Exception as e:
            logger.error(f"CampfireBot command error: {e}")
            return {"error": str(e), "bot": self.bot_name}
    
    async def scan_community_threads(self, payload: Dict) -> Dict:
        """Scan and cache recent community threads"""
        try:
            # [CLAUDE ENHANCEMENT] - Multi-source forum scanning
            sources = [
                {"name": "campfire_main", "url": f"{self.api_base}/threads", "weight": 1.0},
                {"name": "discord_bridge", "url": f"{self.api_base}/discord/threads", "weight": 0.8},
                {"name": "reddit_bridge", "url": f"{self.api_base}/reddit/threads", "weight": 0.7},
                {"name": "github_discussions", "url": f"{self.api_base}/github/discussions", "weight": 0.9}
            ]
            
            all_threads = []
            scan_results = {}
            
            for source in sources:
                try:
                    threads = await self._fetch_threads_from_source(source)
                    all_threads.extend(threads)
                    scan_results[source["name"]] = {
                        "count": len(threads),
                        "status": "success"
                    }
                except Exception as e:
                    scan_results[source["name"]] = {
                        "count": 0,
                        "status": f"error: {str(e)}"
                    }
            
            # Process and categorize threads
            processed_threads = await self._process_and_categorize_threads(all_threads)
            
            # Update cache
            self._update_threads_cache(processed_threads)
            
            # Generate engagement suggestions
            engagement_suggestions = await self._generate_engagement_suggestions(processed_threads)
            
            return {\n                "status": "success",\n                "bot": self.bot_name,\n                "scan_summary": {\n                    "total_threads": len(processed_threads),\n                    "sources": scan_results,\n                    "categories": self._get_category_distribution(processed_threads),\n                    "high_engagement": len([t for t in processed_threads if t.engagement_level == "high"]),\n                    "scan_time": datetime.now().isoformat()\n                },\n                "engagement_suggestions": engagement_suggestions,\n                "trending_topics": self._extract_trending_topics(processed_threads)\n            }
            
        except Exception as e:
            logger.error(f"Community scan error: {e}")
            return {"error": str(e), "bot": self.bot_name}
    
    async def get_relevant_threads(self, payload: Dict) -> Dict:
        """Get threads relevant to user's interests"""
        try:
            user_id = payload.get("user_id", "anonymous")
            interests = payload.get("interests", [])
            category_filter = payload.get("category")
            limit = payload.get("limit", 10)
            
            # Get user profile for personalization
            user_profile = self._get_user_profile(user_id)
            if user_profile:
                interests.extend(user_profile.interests)
                interests.extend(user_profile.preferred_categories)
            
            # Filter and rank threads
            relevant_threads = self._filter_threads_by_relevance(
                interests, category_filter, limit
            )
            
            # [CLAUDE ENHANCEMENT] - Enhanced thread presentation
            thread_data = []
            for thread in relevant_threads:
                thread_info = {
                    "id": thread.id,
                    "title": thread.title,
                    "url": thread.url,
                    "author": thread.author,
                    "created_at": thread.created_at.isoformat(),
                    "replies_count": thread.replies_count,
                    "category": thread.category,
                    "tags": thread.tags,
                    "summary": thread.summary,
                    "relevance_score": thread.relevance_score,
                    "engagement_level": thread.engagement_level,
                    "preview": thread.content_preview,
                    "estimated_read_time": self._estimate_read_time(thread.content_preview),
                    "interaction_suggestions": self._generate_interaction_suggestions(thread),
                    "embedded_url": f"{self.api_base}/embed/thread/{thread.id}"
                }
                thread_data.append(thread_info)
            
            return {
                "status": "success",
                "bot": self.bot_name,
                "threads": thread_data,
                "personalization": {
                    "user_interests": interests,
                    "recommendation_basis": "interest_matching" if interests else "trending",
                    "filter_applied": category_filter
                },
                "actions": {
                    "can_create_thread": True,
                    "can_reply": True,
                    "can_browse_embedded": True
                }
            }
            
        except Exception as e:
            logger.error(f"Get threads error: {e}")
            return {"error": str(e), "bot": self.bot_name}
    
    async def create_community_thread(self, payload: Dict) -> Dict:
        """Create a new thread in the community"""
        try:
            user_id = payload.get("user_id")
            title = payload.get("title")
            content = payload.get("content")
            category = payload.get("category", "general")
            tags = payload.get("tags", [])
            
            if not all([user_id, title, content]):
                return {"error": "Missing required fields: user_id, title, content", "bot": self.bot_name}
            
            # [CLAUDE ENHANCEMENT] - Smart content enhancement
            enhanced_content = await self._enhance_thread_content(content, category, tags)
            suggested_tags = await self._suggest_additional_tags(title, content)
            
            # Create thread via API
            thread_data = {
                "title": title,
                "content": enhanced_content,
                "category": category,
                "tags": list(set(tags + suggested_tags)),
                "author_id": user_id,
                "created_from": "cat_chat",
                "metadata": {
                    "enhanced": True,
                    "ai_assisted": True,
                    "platform": "cat_chat"
                }
            }
            
            response = await self._api_request("POST", "/threads", thread_data)
            
            if response.get("success"):
                thread_id = response.get("thread_id")
                thread_url = response.get("url")
                
                # Update user engagement profile
                self._update_user_engagement(user_id, "created_thread", category, tags)
                
                # Schedule follow-up engagement
                await self._schedule_thread_follow_up(thread_id, user_id)
                
                return {
                    "status": "success",
                    "bot": self.bot_name,
                    "thread": {
                        "id": thread_id,
                        "url": thread_url,
                        "title": title,
                        "category": category,
                        "tags": thread_data["tags"],
                        "enhanced_content": enhanced_content != content,
                        "suggested_tags": suggested_tags
                    },
                    "next_steps": {
                        "share_url": thread_url,
                        "monitor_engagement": True,
                        "follow_up_scheduled": True,
                        "embedded_view": f"{self.api_base}/embed/thread/{thread_id}"
                    }
                }
            else:
                return {"error": response.get("error", "Failed to create thread"), "bot": self.bot_name}
                
        except Exception as e:
            logger.error(f"Thread creation error: {e}")
            return {"error": str(e), "bot": self.bot_name}
    
    async def reply_to_thread(self, payload: Dict) -> Dict:
        """Reply to an existing community thread"""
        try:
            user_id = payload.get("user_id")
            thread_id = payload.get("thread_id")
            content = payload.get("content")
            reply_to_id = payload.get("reply_to_id")  # For nested replies
            
            if not all([user_id, thread_id, content]):
                return {"error": "Missing required fields", "bot": self.bot_name}
            
            # Get thread context for better replies
            thread_context = await self._get_thread_context(thread_id)
            
            # [CLAUDE ENHANCEMENT] - Smart reply enhancement
            enhanced_reply = await self._enhance_reply_content(
                content, thread_context, reply_to_id
            )
            
            reply_data = {
                "content": enhanced_reply,
                "author_id": user_id,
                "thread_id": thread_id,
                "reply_to_id": reply_to_id,
                "created_from": "cat_chat",
                "metadata": {
                    "ai_enhanced": enhanced_reply != content,
                    "context_aware": bool(thread_context),
                    "platform": "cat_chat"
                }
            }
            
            response = await self._api_request("POST", f"/threads/{thread_id}/replies", reply_data)
            
            if response.get("success"):
                reply_id = response.get("reply_id")
                
                # Update user engagement
                self._update_user_engagement(user_id, "replied_to_thread", 
                                           thread_context.get("category"), 
                                           thread_context.get("tags", []))
                
                # Check for mention notifications
                mentions = self._extract_mentions(enhanced_reply)
                if mentions:
                    await self._send_mention_notifications(mentions, reply_id)
                
                return {
                    "status": "success",
                    "bot": self.bot_name,
                    "reply": {
                        "id": reply_id,
                        "content": enhanced_reply,
                        "thread_id": thread_id,
                        "enhanced": enhanced_reply != content,
                        "mentions": mentions
                    },
                    "engagement": {
                        "thread_engagement": thread_context.get("engagement_level"),
                        "your_contribution": "valuable"
                    }
                }
            else:
                return {"error": response.get("error", "Failed to post reply"), "bot": self.bot_name}
                
        except Exception as e:
            logger.error(f"Reply error: {e}")
            return {"error": str(e), "bot": self.bot_name}
    
    async def get_personalized_feed(self, payload: Dict) -> Dict:
        """Get personalized community feed for user"""
        try:
            user_id = payload.get("user_id", "anonymous")
            feed_type = payload.get("type", "mixed")  # trending, recent, mixed, following
            limit = payload.get("limit", 20)
            
            user_profile = self._get_user_profile(user_id)
            
            # [CLAUDE ENHANCEMENT] - Intelligent feed curation
            feed_items = []
            
            if feed_type == "trending":
                feed_items = await self._get_trending_feed(user_profile, limit)
            elif feed_type == "recent":
                feed_items = await self._get_recent_feed(user_profile, limit)
            elif feed_type == "following":
                feed_items = await self._get_following_feed(user_profile, limit)
            else:  # mixed
                feed_items = await self._get_mixed_feed(user_profile, limit)
            
            # Add interaction suggestions
            for item in feed_items:
                item["interaction_suggestions"] = self._generate_interaction_suggestions(item)
                item["estimated_engagement_time"] = self._estimate_engagement_time(item)
            
            return {
                "status": "success",
                "bot": self.bot_name,
                "feed": {
                    "type": feed_type,
                    "items": feed_items,
                    "total_count": len(feed_items),
                    "last_updated": datetime.now().isoformat()
                },
                "personalization": {
                    "based_on_interests": bool(user_profile and user_profile.interests),
                    "engagement_level": user_profile.engagement_score if user_profile else 0,
                    "recommended_actions": self._get_recommended_actions(user_profile)
                },
                "embedded_browser": {
                    "available": True,
                    "base_url": f"{self.api_base}/embed/feed/{user_id}"
                }
            }
            
        except Exception as e:
            logger.error(f"Personalized feed error: {e}")
            return {"error": str(e), "bot": self.bot_name}
    
    async def search_community(self, payload: Dict) -> Dict:
        """Search community content with advanced filtering"""
        try:
            query = payload.get("query", "")
            category = payload.get("category")
            date_range = payload.get("date_range")  # "week", "month", "year"
            sort_by = payload.get("sort_by", "relevance")  # relevance, date, engagement
            limit = payload.get("limit", 15)
            
            if not query:
                return {"error": "Search query required", "bot": self.bot_name}
            
            # [CLAUDE ENHANCEMENT] - Advanced search with AI understanding
            search_params = {
                "query": query,
                "category": category,
                "date_range": date_range,
                "sort_by": sort_by,
                "limit": limit,
                "ai_enhanced": True
            }
            
            # Expand query with related terms
            expanded_query = await self._expand_search_query(query)
            search_params["expanded_query"] = expanded_query
            
            search_results = await self._api_request("GET", "/search", search_params)
            
            if search_results.get("success"):
                results = search_results.get("results", [])
                
                # Add relevance scoring and categorization
                enhanced_results = []
                for result in results:
                    enhanced_result = {
                        **result,
                        "relevance_explanation": self._explain_relevance(result, query),
                        "quick_summary": self._generate_quick_summary(result),
                        "interaction_options": self._get_interaction_options(result),
                        "embedded_url": f"{self.api_base}/embed/{result['type']}/{result['id']}"
                    }
                    enhanced_results.append(enhanced_result)
                
                return {
                    "status": "success",
                    "bot": self.bot_name,
                    "search": {
                        "query": query,
                        "expanded_query": expanded_query,
                        "results": enhanced_results,
                        "total_found": search_results.get("total", len(results)),
                        "search_time": search_results.get("search_time", "unknown")
                    },
                    "suggestions": {
                        "related_searches": await self._get_related_searches(query),
                        "popular_in_category": await self._get_popular_in_category(category),
                        "trending_now": await self._get_current_trending()
                    }
                }
            else:
                return {"error": search_results.get("error", "Search failed"), "bot": self.bot_name}
                
        except Exception as e:
            logger.error(f"Search error: {e}")
            return {"error": str(e), "bot": self.bot_name}
    
    async def get_embedded_browser_data(self, payload: Dict) -> Dict:
        """Get data for embedded community browser within CAT CHAT"""
        try:
            view_type = payload.get("view", "dashboard")  # dashboard, thread, category, profile
            target_id = payload.get("target_id")
            user_id = payload.get("user_id", "anonymous")
            
            # [CLAUDE ENHANCEMENT] - Rich embedded browsing experience
            browser_data = {
                "view_type": view_type,
                "navigation": {
                    "breadcrumbs": [],
                    "back_enabled": False,
                    "forward_enabled": False
                },
                "content": {},
                "sidebar": {},
                "actions": [],
                "styles": {
                    "theme": "cat_chat_integrated",
                    "responsive": True
                }
            }
            
            if view_type == "dashboard":
                browser_data["content"] = await self._get_dashboard_content(user_id)
                browser_data["sidebar"] = await self._get_dashboard_sidebar(user_id)
                browser_data["actions"] = ["create_thread", "search", "browse_categories"]
                
            elif view_type == "thread" and target_id:
                browser_data["content"] = await self._get_thread_content(target_id, user_id)
                browser_data["sidebar"] = await self._get_thread_sidebar(target_id)
                browser_data["actions"] = ["reply", "share", "follow", "bookmark"]
                
            elif view_type == "category" and target_id:
                browser_data["content"] = await self._get_category_content(target_id, user_id)
                browser_data["sidebar"] = await self._get_category_sidebar(target_id)
                browser_data["actions"] = ["create_thread", "follow_category", "filter"]
                
            elif view_type == "profile" and target_id:
                browser_data["content"] = await self._get_profile_content(target_id, user_id)
                browser_data["sidebar"] = await self._get_profile_sidebar(target_id)
                browser_data["actions"] = ["message", "follow", "view_posts"]
            
            # Add universal navigation
            browser_data["navigation"]["breadcrumbs"] = self._build_breadcrumbs(view_type, target_id)
            browser_data["search_bar"] = {
                "enabled": True,
                "placeholder": "Search community...",
                "suggestions_enabled": True
            }
            
            return {
                "status": "success",
                "bot": self.bot_name,
                "embedded_browser": browser_data,
                "integration": {
                    "chat_integration": True,
                    "notification_sync": True,
                    "seamless_navigation": True
                }
            }
            
        except Exception as e:
            logger.error(f"Embedded browser error: {e}")
            return {"error": str(e), "bot": self.bot_name}
    
    # === HELPER METHODS ===
    
    async def _fetch_threads_from_source(self, source: Dict) -> List[CommunityThread]:
        """Fetch threads from a specific source"""
        try:
            response = await self._api_request("GET", source["url"])
            threads = []
            
            for thread_data in response.get("threads", []):
                thread = CommunityThread(
                    id=thread_data.get("id"),
                    title=thread_data.get("title"),
                    url=thread_data.get("url"),
                    author=thread_data.get("author"),
                    created_at=datetime.fromisoformat(thread_data.get("created_at")),
                    updated_at=datetime.fromisoformat(thread_data.get("updated_at")),
                    replies_count=thread_data.get("replies_count", 0),
                    category=thread_data.get("category", "general"),
                    tags=thread_data.get("tags", []),
                    summary=thread_data.get("summary", ""),
                    relevance_score=thread_data.get("relevance_score", 0.5) * source["weight"],
                    engagement_level=thread_data.get("engagement_level", "medium"),
                    content_preview=thread_data.get("content_preview", "")
                )
                threads.append(thread)
            
            return threads
            
        except Exception as e:
            logger.error(f"Error fetching from {source['name']}: {e}")
            return []
    
    async def _api_request(self, method: str, endpoint: str, data: Dict = None) -> Dict:
        """Make API request to Campfire community"""
        try:
            url = f"{self.api_base}{endpoint}"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "CatChat-CampfireBot/1.0"
            }
            
            if method == "GET":
                response = requests.get(url, headers=headers, params=data)
            elif method == "POST":
                response = requests.post(url, headers=headers, json=data)
            elif method == "PUT":
                response = requests.put(url, headers=headers, json=data)
            elif method == "DELETE":
                response = requests.delete(url, headers=headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"success": False, "error": f"API error: {response.status_code}"}
                
        except Exception as e:
            logger.error(f"API request error: {e}")
            return {"success": False, "error": str(e)}
    
    def _get_user_profile(self, user_id: str) -> Optional[UserEngagement]:
        """Get user engagement profile"""
        return self.user_profiles.get(user_id)
    
    def _update_user_engagement(self, user_id: str, action: str, category: str, tags: List[str]):
        """Update user engagement tracking"""
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = UserEngagement(
                user_id=user_id,
                interests=[],
                engagement_history=[],
                preferred_categories=[],
                last_activity=datetime.now(),
                engagement_score=0
            )
        
        profile = self.user_profiles[user_id]
        profile.engagement_history.append(f"{action}:{category}:{datetime.now().isoformat()}")
        profile.last_activity = datetime.now()
        profile.engagement_score += 10  # Simple scoring
        
        # Update interests based on tags
        for tag in tags:
            if tag not in profile.interests and len(profile.interests) < 20:
                profile.interests.append(tag)
        
        # Update preferred categories
        if category not in profile.preferred_categories:
            profile.preferred_categories.append(category)

# Bot metadata
__version__ = "1.0.0"
__description__ = "Community thread manager and engagement bot for Campfire integration"
__author__ = "CAT CHAT Team"
__requirements__ = ["requests", "asyncio"]
