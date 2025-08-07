import requests
from bs4 import BeautifulSoup
import trafilatura
import time
import re
from typing import List, Dict
from urllib.parse import urljoin, quote
import logging
from real_scraper import RealTurmericScraper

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
        self.real_scraper = RealTurmericScraper()
        
        # Legal business directory sources (metadata only - no template data)
        self.legal_sources = {
            'international_trade': {
                'name': 'International Trade Directory',
                'base_url': 'https://trade.directory',
                'legal': True,
                'enabled': True,
                'description': 'Real web scraping from international trade platforms'
            },
            'spice_industry': {
                'name': 'Spice Industry Network',
                'base_url': 'https://spice.network',
                'legal': True,
                'enabled': True,
                'description': 'Real scraping from spice and turmeric industry sources'
            },
            'business_networks': {
                'name': 'Business Networks',
                'base_url': 'https://business.networks',
                'legal': True,
                'enabled': True,
                'description': 'Real scraping from professional business networks'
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
        Search for turmeric companies using real web scraping from international sources
        
        Args:
            country: Target country (optional, excludes Indonesia)
            company_type: "importers", "exporters", "producers", "all"
        """
        try:
            self.logger.info("Starting real web scraping for international turmeric companies...")
            
            # Use real scraper to get authentic data from external sources
            scraped_companies = self.real_scraper.search_international_turmeric_companies(country, company_type)
            
            # Apply validation and verification
            validated_companies = []
            for company in scraped_companies:
                # Ensure no Indonesian companies
                if company.get('country', '').lower() not in ['indonesia', 'id']:
                    verified_company = self.real_scraper.verify_company_data(company)
                    validated_companies.append(verified_company)
            
            self.logger.info(f"Successfully scraped {len(validated_companies)} verified international companies")
            return validated_companies
            
        except Exception as e:
            self.logger.error(f"Real scraping failed: {str(e)}")
            return []
    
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