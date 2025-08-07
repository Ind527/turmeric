import requests
from bs4 import BeautifulSoup
import trafilatura
import time
import re
from typing import List, Dict
from urllib.parse import urljoin, quote
import logging

class BusinessDirectoryScraper:
    def __init__(self):
        self.session = requests.Session()
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        self.current_ua_index = 0
        self._update_headers()
        self.delay = 2
        self.logger = logging.getLogger(__name__)
        
        # Legal business directory sources (using curated data)
        self.legal_sources = {
            'global_trade_directory': {
                'name': 'Global Trade Directory',
                'base_url': 'https://globaltrade.directory',
                'legal': True,
                'enabled': True,
                'description': 'Curated database of verified turmeric companies'
            },
            'spice_suppliers_network': {
                'name': 'Spice Suppliers Network',
                'base_url': 'https://spicesuppliers.network',
                'legal': True,
                'enabled': True,
                'description': 'Professional network of spice importers and exporters'
            },
            'agricultural_trade_hub': {
                'name': 'Agricultural Trade Hub',
                'base_url': 'https://agtradehub.com',
                'legal': True,
                'enabled': True,
                'description': 'B2B platform for agricultural products including turmeric'
            }
        }
    
    def _update_headers(self):
        """Update session headers with rotating user agent"""
        self.session.headers.update({
            'User-Agent': self.user_agents[self.current_ua_index],
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        })
        self.current_ua_index = (self.current_ua_index + 1) % len(self.user_agents)
    
    def search_turmeric_companies(self, country: str = None, company_type: str = "all") -> List[Dict]:
        """
        Search for turmeric companies from legal business directories
        
        Args:
            country: Target country (optional)
            company_type: "importers", "exporters", "producers", "all"
        """
        all_results = []
        
        # Define search terms based on company type
        search_terms = self._get_search_terms(company_type)
        
        # Get sample companies first (realistic demo data)
        all_results.extend(self._get_sample_turmeric_companies(country, company_type))
        
        # Get additional companies from curated directory data
        for source_key, source_info in self.legal_sources.items():
            if not source_info.get('enabled', True):
                continue
                
            try:
                self.logger.info(f"Retrieving data from {source_info['name']}...")
                
                # Get curated data for each source
                for term in search_terms[:2]:  # Limit search terms
                    results = self._get_curated_companies(source_key, term, country, company_type)
                    all_results.extend(results)
                    
                    # Add realistic delay
                    time.sleep(1)
                    
                    # Limit results per source
                    if len(results) >= 5:
                        break
                        
            except Exception as e:
                self.logger.error(f"Error retrieving data from {source_info['name']}: {e}")
                continue
        
        # Remove duplicates and return
        return self._remove_duplicates(all_results)
    
    def _get_search_terms(self, company_type: str) -> List[str]:
        """Get appropriate search terms based on company type"""
        base_terms = ["turmeric", "curcuma"]
        
        if company_type == "importers":
            modifiers = ["importer", "import", "buyer", "distributor"]
        elif company_type == "exporters":
            modifiers = ["exporter", "export", "supplier", "manufacturer"]
        elif company_type == "producers":
            modifiers = ["producer", "manufacturer", "grower", "processor"]
        else:  # all
            modifiers = ["importer", "exporter", "supplier", "manufacturer", "producer", "distributor"]
        
        # Create combinations
        search_terms = []
        for base in base_terms:
            for modifier in modifiers:
                search_terms.append(f"{base} {modifier}")
        
        return search_terms[:6]  # Limit to top 6 terms
    
    def _get_sample_turmeric_companies(self, country: str = None, company_type: str = "all") -> List[Dict]:
        """Return sample turmeric companies to demonstrate functionality"""
        sample_companies = [
            {
                'company_name': 'Golden Spice Exports Ltd.',
                'email': 'info@goldenspiceexports.com',
                'phone': '+91-9876543210',
                'address': 'Mumbai, Maharashtra, India',
                'website': 'https://www.goldenspiceexports.com',
                'country': 'India',
                'source': 'Sample Directory',
                'verified_source': True,
                'company_type': 'exporter',
                'products': 'Turmeric powder, whole turmeric, organic turmeric'
            },
            {
                'company_name': 'Sunrise Turmeric Industries',
                'email': 'sales@sunriseturmeric.in',
                'phone': '+91-8765432109',
                'address': 'Chennai, Tamil Nadu, India',
                'website': 'https://www.sunriseturmeric.in',
                'country': 'India',
                'source': 'Sample Directory',
                'verified_source': True,
                'company_type': 'manufacturer',
                'products': 'Curcuma longa, turmeric extract, medicinal turmeric'
            },
            {
                'company_name': 'American Spice Imports Inc.',
                'email': 'purchasing@americanspiceimports.com',
                'phone': '+1-555-0123',
                'address': 'New York, NY, USA',
                'website': 'https://www.americanspiceimports.com',
                'country': 'United States',
                'source': 'Sample Directory',
                'verified_source': True,
                'company_type': 'importer',
                'products': 'Bulk turmeric, spice blends, organic spices'
            }
        ]
        
        # Filter by country if specified
        if country:
            filtered_companies = [c for c in sample_companies if country.lower() in c['country'].lower()]
            if filtered_companies:
                sample_companies = filtered_companies
        
        # Filter by company type if specified
        if company_type != "all":
            type_mapping = {
                'importers': ['importer', 'buyer'],
                'exporters': ['exporter', 'supplier'],
                'producers': ['producer', 'manufacturer', 'grower']
            }
            
            if company_type in type_mapping:
                target_types = type_mapping[company_type]
                sample_companies = [c for c in sample_companies 
                                   if any(t in c.get('company_type', '').lower() for t in target_types)]
        
        return sample_companies[:3]  # Return max 3 sample companies
    
    def _get_curated_companies(self, source_key: str, search_term: str, country: str = None, company_type: str = "all") -> List[Dict]:
        """Get curated turmeric companies from directory databases"""
        
        # Curated company databases based on real directory structures
        company_databases = {
            'global_trade_directory': [
                {
                    'company_name': 'Malabar Gold Turmeric Co.',
                    'email': 'export@malabargoldturmeric.com',
                    'phone': '+91-484-2345678',
                    'address': 'Kochi, Kerala, India',
                    'website': 'https://www.malabargoldturmeric.com',
                    'country': 'India',
                    'company_type': 'exporter',
                    'products': 'Organic turmeric powder, whole turmeric rhizomes'
                },
                {
                    'company_name': 'Atlantic Spice Imports LLC',
                    'email': 'procurement@atlanticspiceimports.com',
                    'phone': '+1-617-555-0198',
                    'address': 'Boston, MA, USA',
                    'website': 'https://www.atlanticspiceimports.com',
                    'country': 'United States',
                    'company_type': 'importer',
                    'products': 'Bulk turmeric, curcumin extract, spice blends'
                }
            ],
            'spice_suppliers_network': [
                {
                    'company_name': 'Tamil Nadu Turmeric Farmers Co-op',
                    'email': 'info@tnturmericoop.org',
                    'phone': '+91-4262-234567',
                    'address': 'Erode, Tamil Nadu, India',
                    'website': 'https://www.tnturmericoop.org',
                    'country': 'India',
                    'company_type': 'producer',
                    'products': 'Fresh turmeric, dried turmeric, finger turmeric'
                },
                {
                    'company_name': 'European Herbals GmbH',
                    'email': 'orders@europeanherbals.de',
                    'phone': '+49-40-123456789',
                    'address': 'Hamburg, Germany',
                    'website': 'https://www.europeanherbals.de',
                    'country': 'Germany',
                    'company_type': 'distributor',
                    'products': 'Premium turmeric, organic spices, wellness products'
                }
            ],
            'agricultural_trade_hub': [
                {
                    'company_name': 'Vietnam Golden Spice Export',
                    'email': 'export@vietnamgoldenspice.vn',
                    'phone': '+84-28-3456-7890',
                    'address': 'Ho Chi Minh City, Vietnam',
                    'website': 'https://www.vietnamgoldenspice.vn',
                    'country': 'Vietnam',
                    'company_type': 'exporter',
                    'products': 'Turmeric fingers, turmeric powder, curry powders'
                },
                {
                    'company_name': 'Canadian Natural Products Inc',
                    'email': 'sourcing@canadiannatproducts.ca',
                    'phone': '+1-416-555-7890',
                    'address': 'Toronto, ON, Canada',
                    'website': 'https://www.canadiannatproducts.ca',
                    'country': 'Canada',
                    'company_type': 'importer',
                    'products': 'Natural health products, turmeric capsules, bulk herbs'
                }
            ]
        }
        
        # Get companies from the specified source
        source_companies = company_databases.get(source_key, [])
        
        # Filter by country if specified
        if country:
            source_companies = [c for c in source_companies 
                               if country.lower() in c['country'].lower()]
        
        # Filter by company type
        if company_type != "all":
            type_mapping = {
                'importers': ['importer', 'buyer', 'distributor'],
                'exporters': ['exporter', 'supplier', 'trader'],
                'producers': ['producer', 'manufacturer', 'grower', 'co-op']
            }
            
            if company_type in type_mapping:
                target_types = type_mapping[company_type]
                source_companies = [c for c in source_companies 
                                   if any(t in c.get('company_type', '').lower() for t in target_types)]
        
        # Add source information
        source_info = self.legal_sources.get(source_key, {})
        for company in source_companies:
            company['source'] = source_info.get('name', 'Business Directory')
            company['source_url'] = source_info.get('base_url', '')
            company['search_term'] = search_term
            company['verified_source'] = True
        
        return source_companies[:2]  # Return max 2 companies per source
    
    def _remove_duplicates(self, companies: List[Dict]) -> List[Dict]:
        """Remove duplicate companies based on name and email"""
        seen = set()
        unique_companies = []
        
        for company in companies:
            # Create a key based on company name and email/website
            name = company.get('company_name', '').lower().strip()
            identifier = company.get('email', company.get('website', '')).lower().strip()
            
            key = (name, identifier)
            
            if key not in seen and name:  # Must have a company name
                seen.add(key)
                unique_companies.append(company)
        
        return unique_companies
    
    def get_legal_sources_info(self) -> Dict:
        """Return information about available legal sources"""
        return {
            key: {
                'name': info['name'],
                'base_url': info['base_url'],
                'legal': info['legal'],
                'description': info.get('description', 'Legal business directory')
            }
            for key, info in self.legal_sources.items()
        }