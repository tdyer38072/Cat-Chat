"""
AffiliateSparkle Pro - Complete Affiliate Marketing Automation
Handles web dashboards, mobile apps, and third-party tools like Poky
"""

import json
import time
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import hashlib
import csv
import re
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

@dataclass
class AffiliateProduct:
    """Individual affiliate product/campaign"""
    product_title: str
    description: str
    category: str
    price: str
    discount_percent: str
    affiliate_code: str
    product_url: str
    image_url: str
    campaign_name: str
    date_added: datetime
    commission_rate: str = ""
    notes: str = ""
    thumbnail_path: str = ""
    platform: str = ""

class SheinMobileHandler:
    """Handle Shein mobile app automation via Android Debug Bridge"""
    
    def __init__(self):
        self.device_connected = False
    
    async def check_mobile_availability(self) -> Dict[str, Any]:
        """Check if mobile automation is possible"""
        try:
            # Check for ADB connection
            import subprocess
            result = subprocess.run(['adb', 'devices'], capture_output=True, text=True)
            if 'device' in result.stdout:
                self.device_connected = True
                return {
                    'available': True,
                    'method': 'adb',
                    'message': 'Android device detected. Can automate Shein app directly.'
                }
        except:
            pass
        
        return {
            'available': False,
            'method': 'web_fallback',
            'message': 'Mobile automation not available. Will use web-based extraction with user guidance.'
        }
    
    async def extract_from_shein_app(self, config: Dict[str, Any]) -> List[AffiliateProduct]:
        """Extract data directly from Shein mobile app"""
        if not self.device_connected:
            return []
        
        products = []
        try:
            # This would implement actual ADB automation
            # For now, return guidance for manual extraction
            return []
        except Exception as e:
            logger.error(f"Mobile extraction failed: {e}")
            return []

class PokyIntegration:
    """Integration with Poky affiliate tool"""
    
    def __init__(self):
        self.poky_available = False
    
    async def check_poky_integration(self) -> Dict[str, Any]:
        """Check if Poky extension is available"""
        try:
            # Check for Poky browser extension
            # This would need to be implemented based on Poky's API/extension interface
            return {
                'available': False,
                'message': 'Poky integration planned for future release. Use manual extraction for now.'
            }
        except Exception as e:
            return {
                'available': False,
                'error': str(e)
            }
    
    async def extract_via_poky(self, platform: str, filters: Dict[str, Any]) -> List[AffiliateProduct]:
        """Extract affiliate data via Poky extension"""
        # Placeholder for Poky integration
        return []

class UniversalAffiliateExtractor:
    """Universal extractor that adapts to different affiliate platforms"""
    
    def __init__(self):
        self.mobile_handler = SheinMobileHandler()
        self.poky_integration = PokyIntegration()
        
        # Platform-specific configurations
        self.platform_configs = {
            'shein': {
                'login_url': 'https://affiliate.shein.com/login',
                'dashboard_indicators': ['.dashboard', '#dashboard', '[class*="dashboard"]'],
                'product_selectors': ['.campaign-card', '.product-item', '[class*="product"]'],
                'mobile_preferred': True
            },
            'amazon': {
                'login_url': 'https://affiliate-program.amazon.com/',
                'dashboard_indicators': ['.dashboard', '.nav-main'],
                'product_selectors': ['.product-link', '.affiliate-link'],
                'mobile_preferred': False
            },
            'custom': {
                'login_url': None,  # User provided
                'dashboard_indicators': [],  # User guided
                'product_selectors': [],   # Auto-detected
                'mobile_preferred': False
            }
        }
    
    async def extract_platform_data(self, platform: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Main extraction orchestrator"""
        
        # Check for special handling
        if platform == 'shein':
            return await self._handle_shein_extraction(config)
        elif platform == 'amazon':
            return await self._handle_amazon_extraction(config)
        elif platform == 'poky':
            return await self._handle_poky_extraction(config)
        else:
            return await self._handle_custom_extraction(config)
    
    async def _handle_shein_extraction(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced Shein extraction with mobile app support"""
        
        # Check mobile availability first
        mobile_check = await self.mobile_handler.check_mobile_availability()
        
        if mobile_check['available']:
            products = await self.mobile_handler.extract_from_shein_app(config)
            if products:
                return {
                    'success': True,
                    'method': 'mobile_app',
                    'products': products,
                    'message': 'Extracted from Shein mobile app'
                }
        
        # Fallback to web extraction with enhanced guidance
        return await self._web_extraction_with_guidance(
            platform='shein',
            config=config,
            guidance_prompts=[
                "Since Shein often requires mobile app login, here's what to do:",
                "1. If redirected to mobile, use your phone to log in",
                "2. Look for 'Affiliate Center' or 'Creator Center' sections",
                "3. Navigate to 'My Links' or 'Promotions'",
                "4. We'll extract all available product links and campaigns"
            ]
        )
    
    async def _handle_amazon_extraction(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Amazon Associates extraction with Poky integration check"""
        
        # Check Poky first (better for Amazon)
        poky_check = await self.poky_integration.check_poky_integration()
        if poky_check['available']:
            products = await self.poky_integration.extract_via_poky('amazon', config)
            if products:
                return {
                    'success': True,
                    'method': 'poky_integration',
                    'products': products
                }
        
        # Manual extraction with guidance
        return {
            'success': True,
            'method': 'guided_manual',
            'message': 'Amazon requires careful extraction due to TOS',
            'instructions': [
                "⚠️ Amazon has strict automation policies",
                "For Amazon Associates, we recommend:",
                "1. Use Poky extension (if available) for compliant extraction",
                "2. Or manually copy your product links",
                "3. Paste them into our link processor for organization"
            ],
            'alternative_action': 'amazon_link_processor'
        }
    
    async def _handle_poky_extraction(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Direct Poky integration for multiple platforms"""
        
        poky_check = await self.poky_integration.check_poky_integration()
        if not poky_check['available']:
            return {
                'success': False,
                'error': 'Poky integration not available',
                'message': 'Install Poky browser extension for this feature'
            }
        
        # Extract via Poky
        target_platform = config.get('target_platform', 'amazon')
        products = await self.poky_integration.extract_via_poky(target_platform, config)
        
        return {
            'success': True,
            'method': 'poky',
            'products': products,
            'message': f'Extracted {len(products)} products via Poky from {target_platform}'
        }
    
    async def _handle_custom_extraction(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced custom platform extraction"""
        
        return await self._web_extraction_with_guidance(
            platform='custom',
            config=config,
            guidance_prompts=[
                "Custom platform extraction starting...",
                "The bot will adapt to your platform's structure",
                "Provide clear navigation guidance for best results"
            ]
        )
    
    async def _web_extraction_with_guidance(self, platform: str, config: Dict[str, Any], 
                                          guidance_prompts: List[str]) -> Dict[str, Any]:
        """Perform web extraction with user guidance"""
        
        extracted_products = []
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False)
                context = await browser.new_context()
                page = await context.new_page()
                
                try:
                    # Step 1: Navigate to platform
                    start_url = config.get('platform_url', self.platform_configs.get(platform, {}).get('login_url'))
                    if start_url:
                        await page.goto(start_url)
                    else:
                        # Ask user for URL
                        return {
                            'success': True,
                            'action': 'request_url',
                            'message': 'Please provide your affiliate platform URL'
                        }
                    
                    # Step 2: Show guidance and wait for login
                    await self._show_extraction_guidance(page, guidance_prompts)
                    login_result = await self._wait_for_user_login(page, platform)
                    
                    if not login_result['success']:
                        return login_result
                    
                    # Step 3: Navigate to affiliate section
                    affiliate_section = await self._find_affiliate_section(page, config, platform)
                    
                    # Step 4: Extract products with adaptive strategy
                    products = await self._adaptive_product_extraction(page, config, platform)
                    extracted_products.extend(products)
                    
                    # Step 5: Download thumbnails if requested
                    if config.get('download_thumbnails', False):
                        await self._download_thumbnails(products)
                    
                except Exception as e:
                    logger.error(f"Extraction error: {e}")
                    return {'success': False, 'error': str(e)}
                
                finally:
                    await browser.close()
        
        except Exception as e:
            return {'success': False, 'error': f"Browser automation failed: {str(e)}"}
        
        return {
            'success': True,
            'method': 'web_guided',
            'products': extracted_products,
            'count': len(extracted_products)
        }
    
    async def _show_extraction_guidance(self, page, guidance_prompts: List[str]):
        """Show extraction guidance overlay"""
        
        guidance_html = "<br>".join(guidance_prompts)
        
        await page.evaluate(f"""
            const notice = document.createElement('div');
            notice.innerHTML = `
                <div style="position: fixed; top: 20px; right: 20px; z-index: 9999; 
                           background: #2c3e50; color: white; padding: 25px; border-radius: 12px;
                           font-family: Arial; max-width: 400px; box-shadow: 0 6px 30px rgba(0,0,0,0.4);
                           border: 2px solid #3498db;">
                    <h3 style="margin: 0 0 15px 0; color: #3498db;">🔥 AffiliateSparkle</h3>
                    <div style="font-size: 14px; line-height: 1.4;">
                        {guidance_html}
                    </div>
                    <div style="margin-top: 15px; font-size: 12px; opacity: 0.8; font-style: italic;">
                        This notice will disappear once you're logged in.
                    </div>
                </div>
            `;
            document.body.appendChild(notice);
            
            // Auto-remove after 30 seconds or on click
            setTimeout(() => notice.remove(), 30000);
            notice.onclick = () => notice.remove();
        """)
    
    async def _wait_for_user_login(self, page, platform: str) -> Dict[str, Any]:
        """Wait for user login with platform-specific indicators"""
        
        try:
            # Platform-specific login detection
            if platform == 'shein':
                success_indicators = [
                    '[class*="dashboard"]', 
                    '[class*="affiliate"]', 
                    'text=Affiliate Center',
                    'text=Creator Center'
                ]
            elif platform == 'amazon':
                success_indicators = [
                    '.nav-main',
                    '[class*="dashboard"]',
                    'text=Associates Central'
                ]
            else:
                success_indicators = [
                    '[class*="dashboard"]',
                    '[class*="affiliate"]',
                    '[class*="profile"]',
                    '[class*="account"]'
                ]
            
            # Wait for any success indicator
            for indicator in success_indicators:
                try:
                    await page.wait_for_selector(indicator, timeout=10000)
                    # Remove guidance notice
                    await page.evaluate("document.querySelector('div[style*=\"position: fixed\"]')?.remove()")
                    return {'success': True, 'message': 'Login successful'}
                except:
                    continue
            
            # If no specific indicators found, wait for URL change or user confirmation
            await page.wait_for_timeout(5000)  # Give user time
            current_url = page.url
            
            if 'login' not in current_url.lower():
                await page.evaluate("document.querySelector('div[style*=\"position: fixed\"]')?.remove()")
                return {'success': True, 'message': 'Login detected via URL change'}
            
            return {'success': False, 'error': 'Login timeout - please try again'}
            
        except Exception as e:
            return {'success': False, 'error': f'Login detection failed: {str(e)}'}
    
    async def _find_affiliate_section(self, page, config: Dict[str, Any], platform: str) -> bool:
        """Find and navigate to affiliate/campaigns section"""
        
        user_guidance = config.get('scraping_guidance', '').lower()
        
        # Platform-specific navigation
        if platform == 'shein':
            nav_terms = ['affiliate', 'creator', 'links', 'campaigns', 'promotions']
        elif platform == 'amazon':
            nav_terms = ['product', 'links', 'advertising', 'associates']
        else:
            # Extract terms from user guidance
            nav_terms = re.findall(r'\b\w+\b', user_guidance)
            nav_terms.extend(['affiliate', 'campaigns', 'products', 'links'])
        
        # Try to find navigation elements
        for term in nav_terms:
            try:
                # Look for links or buttons with the term
                selectors = [
                    f'a:has-text("{term}")',
                    f'button:has-text("{term}")',
                    f'[aria-label*="{term}"]',
                    f'[title*="{term}"]'
                ]
                
                for selector in selectors:
                    try:
                        element = await page.query_selector(selector)
                        if element:
                            await element.click()
                            await page.wait_for_load_state('networkidle')
                            return True
                    except:
                        continue
            except:
                continue
        
        # If navigation fails, stay on current page
        return False
    
    async def _adaptive_product_extraction(self, page, config: Dict[str, Any], platform: str) -> List[AffiliateProduct]:
        """Adaptive product extraction that works across different layouts"""
        
        products = []
        affiliate_code = config.get('affiliate_code', '')
        campaign_filter = config.get('campaign_filter', '')
        
        try:
            await page.wait_for_load_state('networkidle')
            
            # Strategy 1: Look for known product containers
            product_containers = await self._find_product_containers(page, platform)
            
            if product_containers:
                for container in product_containers[:50]:  # Limit to 50 items
                    try:
                        product = await self._extract_single_product_data(container, affiliate_code, page, platform)
                        if product and self._matches_campaign_filter(product, campaign_filter):
                            products.append(product)
                    except Exception as e:
                        logger.warning(f"Product extraction error: {e}")
                        continue
            
            # Strategy 2: If no containers found, look for affiliate links directly
            if not products:
                products = await self._extract_affiliate_links_direct(page, affiliate_code, platform)
            
            # Strategy 3: Text-based extraction from page content
            if not products:
                products = await self._extract_from_page_text(page, affiliate_code, platform)
            
        except Exception as e:
            logger.error(f"Adaptive extraction failed: {e}")
        
        return products
    
    async def _find_product_containers(self, page, platform: str) -> List[Any]:
        """Find product container elements on the page"""
        
        # Platform-specific selectors
        if platform == 'shein':
            selectors = [
                '.campaign-card', '.product-card', '.affiliate-item',
                '[class*="campaign"]', '[class*="product"]', '[class*="link"]'
            ]
        elif platform == 'amazon':
            selectors = [
                '.product-link', '.affiliate-link', '.asin-item',
                '[class*="product"]', '[class*="item"]'
            ]
        else:
            # Generic selectors for unknown platforms
            selectors = [
                '[class*="product"]', '[class*="item"]', '[class*="card"]',
                '[class*="campaign"]', '[class*="link"]', '[class*="promo"]'
            ]
        
        containers = []
        for selector in selectors:
            try:
                elements = await page.query_selector_all(selector)
                if elements and len(elements) > 2:  # Must have multiple items
                    containers = elements
                    break
            except:
                continue
        
        # If no specific containers, look for repeated div patterns
        if not containers:
            try:
                # Find divs that appear multiple times (likely product listings)
                all_divs = await page.query_selector_all('div[class]')
                class_counts = {}
                
                for div in all_divs:
                    class_name = await div.get_attribute('class')
                    if class_name and len(class_name.split()) <= 3:  # Simple class names
                        class_counts[class_name] = class_counts.get(class_name, 0) + 1
                
                # Find most common class (likely product items)
                if class_counts:
                    most_common_class = max(class_counts, key=class_counts.get)
                    if class_counts[most_common_class] >= 3:
                        containers = await page.query_selector_all(f'div.{most_common_class.split()[0]}')
            except:
                pass
        
        return containers
    
    async def _extract_single_product_data(self, element, affiliate_code: str, page, platform: str) -> Optional[AffiliateProduct]:
        """Extract data from a single product element"""
        
        try:
            # Get all text content
            text_content = await element.inner_text()
            if not text_content or len(text_content.strip()) < 10:
                return None
            
            # Extract title (look for prominent text)
            title_selectors = ['h1', 'h2', 'h3', 'h4', '.title', '[class*="title"]', '[class*="name"]', 'strong', 'b']
            title = ""
            for selector in title_selectors:
                try:
                    title_elem = await element.query_selector(selector)
                    if title_elem:
                        title = await title_elem.inner_text()
                        if title and len(title.strip()) > 5:
                            break
                except:
                    continue
            
            if not title:
                # Use first line of text as title
                lines = text_content.split('\n')
                title = lines[0].strip() if lines else "Unknown Product"
            
            # Extract description
            description = ""
            desc_selectors = ['.description', '.desc', 'p', '.content']
            for selector in desc_selectors:
                try:
                    desc_elem = await element.query_selector(selector)
                    if desc_elem:
                        desc_text = await desc_elem.inner_text()
                        if desc_text and len(desc_text) > len(title):
                            description = desc_text
                            break
                except:
                    continue
            
            if not description:
                description = text_content[:200] + "..." if len(text_content) > 200 else text_content
            
            # Extract price
            price_patterns = [r'\$[\d,]+\.?\d*', r'€[\d,]+\.?\d*', r'£[\d,]+\.?\d*', r'[\d,]+\.?\d*\s*USD']
            price = ""
            for pattern in price_patterns:
                matches = re.findall(pattern, text_content)
                if matches:
                    price = matches[0]
                    break
            
            # Extract discount
            discount_patterns = [r'(\d+)%\s*off', r'save\s*(\d+)%', r'(\d+)%\s*discount']
            discount = ""
            for pattern in discount_patterns:
                matches = re.findall(pattern, text_content, re.IGNORECASE)
                if matches:
                    discount = f"{matches[0]}%"
                    break
            
            # Extract URLs
            product_url = ""
            affiliate_links = []
            
            # Look for links in element
            links = await element.query_selector_all('a')
            for link in links:
                try:
                    href = await link.get_attribute('href')
                    if href:
                        if affiliate_code and affiliate_code in href:
                            affiliate_links.append(href)
                        elif 'product' in href.lower() or 'item' in href.lower():
                            product_url = href
                except:
                    continue
            
            if affiliate_links:
                product_url = affiliate_links[0]
            
            # Extract image
            image_url = ""
            try:
                img_elem = await element.query_selector('img')
                if img_elem:
                    image_url = await img_elem.get_attribute('src') or await img_elem.get_attribute('data-src')
            except:
                pass
            
            # Determine category
            category = self._categorize_product(title, description, platform)
            
            # Extract/generate affiliate code
            final_affiliate_code = affiliate_code
            if not final_affiliate_code and product_url:
                # Try to extract from URL
                code_patterns = [r'[?&](?:aff|ref|affiliate|code|id)=([^&]+)', r'/([A-Za-z0-9]{8,})', r'=([A-Za-z0-9]{6,})']
                for pattern in code_patterns:
                    match = re.search(pattern, product_url)
                    if match:
                        final_affiliate_code = match.group(1)
                        break
            
            return AffiliateProduct(
                product_title=title.strip()[:200],
                description=description.strip()[:500],
                category=category,
                price=price,
                discount_percent=discount,
                affiliate_code=final_affiliate_code,
                product_url=product_url,
                image_url=image_url or "",
                campaign_name=await self._determine_campaign_name(page, platform),
                date_added=datetime.now(),
                platform=platform
            )
            
        except Exception as e:
            logger.warning(f"Single product extraction failed: {e}")
            return None
    
    async def _extract_affiliate_links_direct(self, page, affiliate_code: str, platform: str) -> List[AffiliateProduct]:
        """Direct extraction of affiliate links from page"""
        
        products = []
        
        try:
            # Get page content
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Find all links
            links = soup.find_all('a', href=True)
            
            for link in links:
                href = link['href']
                
                # Check if it's an affiliate link
                if (affiliate_code and affiliate_code in href) or \
                   any(term in href.lower() for term in ['affiliate', 'ref=', 'aff=', 'tracking']):
                    
                    link_text = link.get_text(strip=True)
                    if len(link_text) > 5:  # Must have meaningful text
                        
                        product = AffiliateProduct(
                            product_title=link_text[:200],
                            description=f"Affiliate link from {platform}",
                            category=self._categorize_product(link_text, "", platform),
                            price="",
                            discount_percent="",
                            affiliate_code=affiliate_code,
                            product_url=href,
                            image_url="",
                            campaign_name=await self._determine_campaign_name(page, platform),
                            date_added=datetime.now(),
                            platform=platform
                        )
                        
                        products.append(product)
                        
                        if len(products) >= 20:  # Limit results
                            break
        
        except Exception as e:
            logger.error(f"Direct link extraction failed: {e}")
        
        return products
    
    async def _extract_from_page_text(self, page, affiliate_code: str, platform: str) -> List[AffiliateProduct]:
        """Extract product info from page text content"""
        
        products = []
        
        try:
            text_content = await page.evaluate('document.body.innerText')
            
            # Look for product-like patterns in text
            product_patterns = [
                r'([A-Z][^.!?]*(?:dress|shirt|shoe|bag|phone|laptop|watch)[^.!?]*)',
                r'([A-Z][^.!?]*\$[\d,]+\.?\d*[^.!?]*)',
                r'([A-Z][^.!?]*\d+%\s*off[^.!?]*)'
            ]
            
            found_products = set()
            
            for pattern in product_patterns:
                matches = re.findall(pattern, text_content, re.IGNORECASE)
                for match in matches:
                    if len(match) > 20 and match not in found_products:
                        found_products.add(match)
                        
                        product = AffiliateProduct(
                            product_title=match[:100],
                            description=match[:300],
                            category=self._categorize_product(match, "", platform),
                            price=re.search(r'\$[\d,]+\.?\d*', match).group() if re.search(r'\$[\d,]+\.?\d*', match) else "",
                            discount_percent=re.search(r'(\d+)%', match).group() if re.search(r'(\d+)%', match) else "",
                            affiliate_code=affiliate_code,
                            product_url=page.url,
                            image_url="",
                            campaign_name=await self._determine_campaign_name(page, platform),
                            date_added=datetime.now(),
                            platform=platform
                        )
                        
                        products.append(product)
                        
                        if len(products) >= 10:
                            break
                
                if len(products) >= 10:
                    break
        
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
        
        return products
    
    def _categorize_product(self, title: str, description: str, platform: str) -> str:
        """Categorize product based on title and description"""
        
        text = (title + " " + description).lower()
        
        # Platform-specific categories
        if platform == 'shein':
            categories = {
                'Women\'s Clothing': ['dress', 'skirt', 'top', 'blouse', 'women', 'female'],
                'Men\'s Clothing': ['men', 'male', 'guy', 'shirt', 'pants'],
                'Accessories': ['bag', 'purse', 'wallet', 'jewelry', 'watch'],
                'Shoes': ['shoe', 'boot', 'sneaker', 'heel', 'sandal'],
                'Home & Living': ['home', 'decor', 'kitchen', 'bedroom', 'living'],
                'Beauty': ['beauty', 'makeup', 'skincare', 'cosmetic']
            }
        elif platform == 'amazon':
            categories = {
                'Electronics': ['phone', 'laptop', 'tablet', 'tv', 'computer', 'tech'],
                'Books': ['book', 'novel', 'guide', 'manual', 'reading'],
                'Home & Garden': ['home', 'garden', 'kitchen', 'furniture'],
                'Clothing': ['dress', 'shirt', 'pants', 'clothing', 'apparel'],
                'Health': ['health', 'vitamin', 'supplement', 'fitness'],
                'Toys': ['toy', 'game', 'puzzle', 'kids', 'children']
            }
        else:
            categories = {
                'Fashion': ['dress', 'shirt', 'clothing', 'fashion', 'style'],
                'Technology': ['tech', 'digital', 'electronic', 'computer'],
                'Home': ['home', 'house', 'kitchen', 'living'],
                'Health': ['health', 'fitness', 'wellness', 'beauty'],
                'Entertainment': ['game', 'book', 'movie', 'music']
            }
        
        for category, keywords in categories.items():
            if any(keyword in text for keyword in keywords):
                return category
        
        return 'General'
    
    async def _determine_campaign_name(self, page, platform: str) -> str:
        """Determine campaign name from page context"""
        
        try:
            # Check page title
            page_title = await page.title()
            if any(word in page_title.lower() for word in ['campaign', 'sale', 'promo', 'offer']):
                return page_title[:50]
            
            # Check for campaign headers
            header_selectors = ['h1', 'h2', '.campaign-title', '.promo-title', '[class*="campaign"]']
            for selector in header_selectors:
                try:
                    header = await page.query_selector(selector)
                    if header:
                        header_text = await header.inner_text()
                        if header_text and len(header_text) < 100:
                            return header_text.strip()
                except:
                    continue
            
            # Extract from URL
            url = page.url
            url_parts = url.split('/')
            for part in url_parts:
                if any(word in part.lower() for word in ['campaign', 'sale', 'promo']):
                    return part.replace('-', ' ').replace('_', ' ').title()
            
            # Default based on platform
            if platform == 'shein':
                return 'Shein Affiliate Campaign'
            elif platform == 'amazon':
                return 'Amazon Associates'
            else:
                return 'Affiliate Campaign'
        
        except:
            return 'General Campaign'
    
    def _matches_campaign_filter(self, product: AffiliateProduct, campaign_filter: str) -> bool:
        """Check if product matches campaign filter"""
        
        if not campaign_filter:
            return True
        
        filter_lower = campaign_filter.lower()
        return (filter_lower in product.campaign_name.lower() or 
                filter_lower in product.product_title.lower() or
                filter_lower in product.category.lower())
    
    async def _download_thumbnails(self, products: List[AffiliateProduct]):
        """Download thumbnail images for products"""
        
        thumbnails_dir = Path("output/affiliate_campaigns/thumbnails")
        thumbnails_dir.mkdir(parents=True, exist_ok=True)
        
        for i, product in enumerate(products):
            if not product.image_url:
                continue
            
            try:
                response = requests.get(product.image_url, timeout=10, headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                })
                
                if response.status_code == 200:
                    # Create filename
                    ext = '.jpg'
                    if 'png' in product.image_url.lower():
                        ext = '.png'
                    
                    filename = f"thumb_{i}_{hashlib.md5(product.image_url.encode()).hexdigest()[:8]}{ext}"
                    filepath = thumbnails_dir / filename
                    
                    # Save thumbnail
                    with open(filepath, 'wb') as f:
                        f.write(response.content)
                    
                    product.thumbnail_path = str(filepath)
            
            except Exception as e:
                logger.warning(f"Failed to download thumbnail: {e}")

class LinkProcessor:
    """Process manually provided affiliate links"""
    
    def process_link_list(self, links: List[str], affiliate_code: str, platform: str = 'manual') -> List[AffiliateProduct]:
        """Process a list of affiliate links into structured data"""
        
        products = []
        
        for i, link in enumerate(links):
            if not link.strip():
                continue
            
            try:
                # Extract info from URL
                title = self._extract_title_from_url(link)
                category = self._categorize_from_url(link, platform)
                
                product = AffiliateProduct(
                    product_title=title,
                    description=f"Manually added {platform} affiliate link",
                    category=category,
                    price="",
                    discount_percent="",
                    affiliate_code=affiliate_code,
                    product_url=link,
                    image_url="",
                    campaign_name=f"Manual {platform.title()} Links",
                    date_added=datetime.now(),
                    platform=platform
                )
                
                products.append(product)
                
            except Exception as e:
                logger.warning(f"Failed to process link {link}: {e}")
        
        return products
    
    def _extract_title_from_url(self, url: str) -> str:
        """Extract likely product title from URL"""
        
        # Remove protocol and domain
        path = url.split('/')[-1] if '/' in url else url
        
        # Clean up path
        title = path.replace('-', ' ').replace('_', ' ').replace('%20', ' ')
        
        # Remove common URL parameters
        title = re.sub(r'\?.*$', '', title)
        title = re.sub(r'\.html?$', '', title, re.IGNORECASE)
        
        # Capitalize
        title = ' '.join(word.capitalize() for word in title.split())
        
        return title[:100] if title else "Affiliate Product"
    
    def _categorize_from_url(self, url: str, platform: str) -> str:
        """Categorize product based on URL patterns"""
        
        url_lower = url.lower()
        
        if 'amazon' in url_lower:
            if '/dp/' in url_lower or '/gp/product/' in url_lower:
                return 'Amazon Product'
        elif 'shein' in url_lower:
            return 'Shein Product'
        
        # Generic categorization
        if any(term in url_lower for term in ['clothing', 'fashion', 'dress']):
            return 'Fashion'
        elif any(term in url_lower for term in ['tech', 'electronic', 'computer']):
            return 'Technology'
        elif any(term in url_lower for term in ['home', 'kitchen', 'furniture']):
            return 'Home & Living'
        else:
            return 'General'

# Export for main engine
__all__ = ['UniversalAffiliateExtractor', 'LinkProcessor', 'AffiliateProduct']
