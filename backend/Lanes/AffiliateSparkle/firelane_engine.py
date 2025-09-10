"""
Updated AffiliateSparkle with enhanced automation engine
"""

from affiliate_automation_engine import UniversalAffiliateExtractor, LinkProcessor, AffiliateProduct
import json
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime
import openpyxl
import csv

logger = logging.getLogger(__name__)

class AffiliateSparkleFireLane:
    """Enhanced affiliate marketing automation with multi-platform support"""
    
    def __init__(self):
        self.extractor = UniversalAffiliateExtractor()
        self.link_processor = LinkProcessor()
        self.output_dir = Path("output/affiliate_campaigns")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.lane_info = {
            'id': 'affiliate_sparkle',
            'name': 'AffiliateSparkle Pro',
            'price': 49.99,
            'license': 'lifetime_commercial',
            'description': 'Universal affiliate data extraction - Handles web dashboards, mobile apps, and tools like Poky'
        }
    
    def get_firelane_config(self) -> Dict[str, Any]:
        return {
            'lane_id': 'affiliate_sparkle',
            'name': 'AffiliateSparkle Pro',
            'description': 'Extract affiliate data from any platform - Shein (mobile app support), Amazon (Poky integration), custom platforms',
            'category': 'Marketing',
            'price': 49.99,
            'form_fields': [
                {
                    'id': 'platform',
                    'label': 'Select Platform',
                    'type': 'select',
                    'options': [
                        {'value': 'shein', 'label': '👗 Shein (Mobile App + Web)'},
                        {'value': 'amazon', 'label': '📦 Amazon (Poky Integration)'},
                        {'value': 'poky', 'label': '🔧 Poky Extension (Multi-platform)'},
                        {'value': 'manual_links', 'label': '📝 Process My Links'},
                        {'value': 'custom', 'label': '🌐 Custom Platform'}
                    ]
                },
                {
                    'id': 'affiliate_code',
                    'label': 'Your Affiliate Code',
                    'type': 'text',
                    'placeholder': 'YOUR_AFFILIATE_ID'
                },
                {
                    'id': 'manual_links',
                    'label': 'Paste Your Affiliate Links (one per line)',
                    'type': 'textarea',
                    'placeholder': 'https://...\nhttps://...',
                    'depends_on': 'platform',
                    'show_when': 'manual_links'
                },
                {
                    'id': 'scraping_guidance',
                    'label': 'Navigation Guidance',
                    'type': 'textarea',
                    'placeholder': 'Describe where your affiliate links are located...'
                },
                {
                    'id': 'category_filter',
                    'label': 'Focus on Categories (optional)',
                    'type': 'text',
                    'placeholder': 'e.g., electronics, fashion, top sellers'
                },
                {
                    'id': 'download_thumbnails',
                    'label': 'Download Product Images',
                    'type': 'boolean',
                    'default': False
                },
                {
                    'id': 'export_formats',
                    'label': 'Export Formats',
                    'type': 'multiselect',
                    'options': [
                        {'value': 'excel', 'label': '📊 Excel'},
                        {'value': 'csv', 'label': '📄 CSV'},
                        {'value': 'google_sheets', 'label': '📋 Google Sheets'}
                    ],
                    'default': ['excel', 'csv']
                }
            ],
            'legal_disclaimer': {
                'title': '⚖️ LEGAL COMPLIANCE REQUIRED',
                'content': [
                    '🔐 Only use on platforms where you are a legitimate affiliate',
                    '✅ Manual login verification required',
                    '📋 Extracts only YOUR affiliate data',
                    '⚠️ Respect platform terms of service'
                ]
            }
        }
    
    async def execute_firelane(self, form_data: Dict[str, Any], chat_context: str = "") -> Dict[str, Any]:
        platform = form_data.get('platform')
        
        try:
            if platform == 'manual_links':
                return await self._process_manual_links(form_data)
            elif platform == 'poky':
                return await self._handle_poky_extraction(form_data)
            else:
                return await self._handle_platform_extraction(platform, form_data)
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def _process_manual_links(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process manually provided affiliate links"""
        
        links_text = form_data.get('manual_links', '')
        affiliate_code = form_data.get('affiliate_code', '')
        
        links = [link.strip() for link in links_text.split('\n') if link.strip()]
        
        if not links:
            return {'success': False, 'error': 'No links provided'}
        
        products = self.link_processor.process_link_list(links, affiliate_code)
        
        # Generate exports
        export_files = self._generate_exports(products, form_data.get('export_formats', ['excel']))
        
        return {
            'success': True,
            'method': 'manual_processing',
            'products_processed': len(products),
            'export_files': export_files,
            'summary': f"Processed {len(products)} affiliate links into organized spreadsheets"
        }
    
    async def _handle_poky_extraction(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle Poky extension integration"""
        
        # Check Poky availability
        poky_check = await self.extractor.poky_integration.check_poky_integration()
        
        if not poky_check['available']:
            return {
                'success': False,
                'error': 'Poky extension not detected',
                'instructions': [
                    "🔧 Poky Integration Required",
                    "1. Install Poky browser extension",
                    "2. Configure with your affiliate accounts",
                    "3. Return to AffiliateSparkle for automated extraction",
                    "",
                    "Alternative: Use manual links processing or platform-specific extraction"
                ]
            }
        
        # Extract via Poky
        result = await self.extractor.extract_platform_data('poky', form_data)
        
        if result['success']:
            export_files = self._generate_exports(result['products'], form_data.get('export_formats', ['excel']))
            result['export_files'] = export_files
        
        return result
    
    async def _handle_platform_extraction(self, platform: str, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle platform-specific extraction"""
        
        result = await self.extractor.extract_platform_data(platform, form_data)
        
        if result['success'] and 'products' in result:
            # Generate exports
            export_files = self._generate_exports(result['products'], form_data.get('export_formats', ['excel']))
            result['export_files'] = export_files
            
            # Generate summary
            result['summary'] = self._generate_summary(result['products'])
        
        return result
    
    def _generate_exports(self, products: List[AffiliateProduct], formats: List[str]) -> List[str]:
        """Generate export files in requested formats"""
        
        output_files = []
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if 'excel' in formats:
            excel_file = self._create_excel(products, timestamp)
            output_files.append(excel_file)
        
        if 'csv' in formats:
            csv_file = self._create_csv(products, timestamp)
            output_files.append(csv_file)
        
        if 'google_sheets' in formats:
            gs_file = self._create_google_sheets(products, timestamp)
            output_files.append(gs_file)
        
        return output_files
    
    def _create_excel(self, products: List[AffiliateProduct], timestamp: str) -> str:
        """Create Excel export"""
        
        filename = f"affiliate_data_{timestamp}.xlsx"
        filepath = self.output_dir / filename
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Affiliate Products"
        
        # Headers
        headers = ['Product Title', 'Description', 'Category', 'Price', 'Discount %', 
                  'Affiliate Code', 'Product URL', 'Image URL', 'Campaign', 'Platform', 'Date Added']
        
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header).font = openpyxl.styles.Font(bold=True)
        
        # Data
        for row, product in enumerate(products, 2):
            ws.cell(row=row, column=1, value=product.product_title)
            ws.cell(row=row, column=2, value=product.description)
            ws.cell(row=row, column=3, value=product.category)
            ws.cell(row=row, column=4, value=product.price)
            ws.cell(row=row, column=5, value=product.discount_percent)
            ws.cell(row=row, column=6, value=product.affiliate_code)
            ws.cell(row=row, column=7, value=product.product_url)
            ws.cell(row=row, column=8, value=product.image_url)
            ws.cell(row=row, column=9, value=product.campaign_name)
            ws.cell(row=row, column=10, value=product.platform)
            ws.cell(row=row, column=11, value=product.date_added.strftime("%Y-%m-%d"))
        
        wb.save(filepath)
        return str(filepath)
    
    def _create_csv(self, products: List[AffiliateProduct], timestamp: str) -> str:
        """Create CSV export"""
        
        filename = f"affiliate_data_{timestamp}.csv"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            writer.writerow(['Product Title', 'Description', 'Category', 'Price', 'Discount %',
                           'Affiliate Code', 'Product URL', 'Image URL', 'Campaign', 'Platform', 'Date Added'])
            
            for product in products:
                writer.writerow([
                    product.product_title, product.description, product.category,
                    product.price, product.discount_percent, product.affiliate_code,
                    product.product_url, product.image_url, product.campaign_name,
                    product.platform, product.date_added.strftime("%Y-%m-%d")
                ])
        
        return str(filepath)
    
    def _create_google_sheets(self, products: List[AffiliateProduct], timestamp: str) -> str:
        """Create Google Sheets compatible CSV"""
        
        filename = f"affiliate_data_google_sheets_{timestamp}.csv"
        return self._create_csv(products, timestamp.replace('.csv', ''))  # Reuse CSV logic
    
    def _generate_summary(self, products: List[AffiliateProduct]) -> Dict[str, Any]:
        """Generate extraction summary"""
        
        if not products:
            return {'total': 0}
        
        categories = {}
        platforms = {}
        
        for product in products:
            categories[product.category] = categories.get(product.category, 0) + 1
            platforms[product.platform] = platforms.get(product.platform, 0) + 1
        
        return {
            'total': len(products),
            'categories': categories,
            'platforms': platforms,
            'top_category': max(categories, key=categories.get) if categories else 'None'
        }

# Export for CAT CHAT
def get_firelane_instance():
    return AffiliateSparkleFireLane()

__all__ = ['AffiliateSparkleFireLane', 'get_firelane_instance']
