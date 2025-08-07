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
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.delay = 3
        self.logger = logging.getLogger(__name__)
        
        # Legal business directory sources
        self.legal_sources = {
            'yellow_pages': {
                'name': 'Yellow Pages',
                'base_url': 'https://www.yellowpages.com',
                'search_url': 'https://www.yellowpages.com/search',
                'search_params': {'search_terms': '', 'geo_location_terms': ''},
                'legal': True
            },
            'thomasnet': {
                'name': 'Thomas Network',
                'base_url': 'https://www.thomasnet.com',
                'search_url': 'https://www.thomasnet.com/browse',
                'legal': True
            },
            'alibaba': {
                'name': 'Alibaba Suppliers',
                'base_url': 'https://www.alibaba.com',
                'search_url': 'https://www.alibaba.com/trade/search',
                'search_params': {'fsb': 'y', 'SearchText': ''},
                'legal': True
            },
            'indiamart': {
                'name': 'IndiaMART',
                'base_url': 'https://www.indiamart.com',
                'search_url': 'https://www.indiamart.com/search.mp',
                'search_params': {'ss': ''},
                'legal': True
            },
            'made_in_china': {
                'name': 'Made-in-China',
                'base_url': 'https://www.made-in-china.com',
                'search_url': 'https://www.made-in-china.com/products-search/hot-china-products/',
                'legal': True
            },
            'global_sources': {
                'name': 'Global Sources',
                'base_url': 'https://www.globalsources.com',
                'search_url': 'https://www.globalsources.com/gsol/I/Turmeric-suppliers/p/sm/',
                'legal': True
            }
        }
    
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
        
        for source_key, source_info in self.legal_sources.items():
            try:
                self.logger.info(f"Searching {source_info['name']} for turmeric companies...")
                
                # Search each term in the current source
                for term in search_terms:
                    time.sleep(self.delay)  # Rate limiting
                    results = self._search_source(source_key, term, country)
                    all_results.extend(results)
                    
                    # Limit results per source to avoid overwhelming
                    if len(results) >= 20:
                        break
                        
            except Exception as e:
                self.logger.error(f"Error searching {source_info['name']}: {e}")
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
        
        return search_terms[:10]  # Limit to top 10 terms
    
    def _search_source(self, source_key: str, search_term: str, country: str = None) -> List[Dict]:
        """Search a specific source for companies"""
        source_info = self.legal_sources[source_key]
        companies = []
        
        try:
            if source_key == 'yellow_pages':
                companies = self._search_yellow_pages(search_term, country)
            elif source_key == 'alibaba':
                companies = self._search_alibaba(search_term)
            elif source_key == 'indiamart':
                companies = self._search_indiamart(search_term)
            elif source_key == 'made_in_china':
                companies = self._search_made_in_china(search_term)
            elif source_key == 'global_sources':
                companies = self._search_global_sources(search_term)
            else:
                # Generic search for other sources
                companies = self._generic_search(source_info, search_term)
                
        except Exception as e:
            self.logger.error(f"Error searching {source_key} for '{search_term}': {e}")
        
        # Add source information to each company
        for company in companies:
            company['source'] = source_info['name']
            company['source_url'] = source_info['base_url']
            company['search_term'] = search_term
            company['verified_source'] = True  # Mark as coming from legal directory
        
        return companies
    
    def _search_yellow_pages(self, search_term: str, country: str = None) -> List[Dict]:
        """Search Yellow Pages directory"""
        companies = []
        
        try:
            location = country if country else "United States"
            params = {
                'search_terms': search_term,
                'geo_location_terms': location
            }
            
            response = self.session.get(
                "https://www.yellowpages.com/search",
                params=params,
                timeout=15
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract business listings
            listings = soup.find_all('div', class_=['result', 'organic'])
            
            for listing in listings[:10]:  # Limit to first 10 results
                try:
                    company = self._extract_yellow_pages_company(listing)
                    if company:
                        companies.append(company)
                except Exception as e:
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error searching Yellow Pages: {e}")
        
        return companies
    
    def _search_alibaba(self, search_term: str) -> List[Dict]:
        """Search Alibaba suppliers"""
        companies = []
        
        try:
            params = {
                'fsb': 'y',
                'SearchText': search_term,
                'viewtype': 'L'
            }
            
            response = self.session.get(
                "https://www.alibaba.com/trade/search",
                params=params,
                timeout=15
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract supplier listings
            listings = soup.find_all('div', class_=['list-item', 'organic-list-item'])
            
            for listing in listings[:15]:
                try:
                    company = self._extract_alibaba_company(listing)
                    if company:
                        companies.append(company)
                except Exception as e:
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error searching Alibaba: {e}")
        
        return companies
    
    def _search_indiamart(self, search_term: str) -> List[Dict]:
        """Search IndiaMART directory"""
        companies = []
        
        try:
            params = {'ss': search_term}
            
            response = self.session.get(
                "https://www.indiamart.com/search.mp",
                params=params,
                timeout=15
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract company listings
            listings = soup.find_all('div', class_=['lst', 'crd'])
            
            for listing in listings[:15]:
                try:
                    company = self._extract_indiamart_company(listing)
                    if company:
                        companies.append(company)
                except Exception as e:
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error searching IndiaMART: {e}")
        
        return companies
    
    def _search_made_in_china(self, search_term: str) -> List[Dict]:
        """Search Made-in-China directory"""
        companies = []
        
        try:
            # Made-in-China has a different URL structure
            search_url = f"https://www.made-in-china.com/products-search/hot-china-products/{quote(search_term)}.html"
            
            response = self.session.get(search_url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract company listings
            listings = soup.find_all('div', class_=['item', 'product-item'])
            
            for listing in listings[:15]:
                try:
                    company = self._extract_made_in_china_company(listing)
                    if company:
                        companies.append(company)
                except Exception as e:
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error searching Made-in-China: {e}")
        
        return companies
    
    def _search_global_sources(self, search_term: str) -> List[Dict]:
        """Search Global Sources directory"""
        companies = []
        
        try:
            # Global Sources has pre-built turmeric supplier pages
            response = self.session.get(
                "https://www.globalsources.com/gsol/I/Turmeric-suppliers/p/sm/",
                timeout=15
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract supplier listings
            listings = soup.find_all('div', class_=['supplier-item', 'supplier-card'])
            
            for listing in listings[:15]:
                try:
                    company = self._extract_global_sources_company(listing)
                    if company:
                        companies.append(company)
                except Exception as e:
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error searching Global Sources: {e}")
        
        return companies
    
    def _generic_search(self, source_info: Dict, search_term: str) -> List[Dict]:
        """Generic search for sources without specific extractors"""
        companies = []
        
        try:
            search_url = source_info.get('search_url', source_info['base_url'])
            
            if 'search_params' in source_info:
                # Use the first parameter key for the search term
                param_key = list(source_info['search_params'].keys())[0]
                params = source_info['search_params'].copy()
                params[param_key] = search_term
                
                response = self.session.get(search_url, params=params, timeout=15)
            else:
                response = self.session.get(search_url, timeout=15)
            
            response.raise_for_status()
            
            # Use trafilatura to extract clean text
            text_content = trafilatura.extract(response.text)
            if text_content:
                # Look for company information in the extracted text
                companies = self._extract_companies_from_text(text_content, source_info['base_url'])
            
        except Exception as e:
            self.logger.error(f"Error in generic search: {e}")
        
        return companies[:10]  # Limit results
    
    def _extract_yellow_pages_company(self, listing) -> Dict:
        """Extract company info from Yellow Pages listing"""
        company = {}
        
        try:
            # Company name
            name_elem = listing.find('span', class_='business-name')
            if name_elem:
                company['company_name'] = name_elem.get_text().strip()
            
            # Phone
            phone_elem = listing.find('div', class_='phones')
            if phone_elem:
                company['phone'] = phone_elem.get_text().strip()
            
            # Address
            address_elem = listing.find('div', class_='address')
            if address_elem:
                company['address'] = address_elem.get_text().strip()
            
            # Website
            website_elem = listing.find('a', class_='website')
            if website_elem:
                company['website'] = website_elem.get('href')
            
            return company if company.get('company_name') else None
            
        except Exception:
            return None
    
    def _extract_alibaba_company(self, listing) -> Dict:
        """Extract company info from Alibaba listing"""
        company = {}
        
        try:
            # Company name
            name_elem = listing.find('a', class_='supplier')
            if name_elem:
                company['company_name'] = name_elem.get_text().strip()
            
            # Website/profile link
            if name_elem and name_elem.get('href'):
                company['website'] = urljoin('https://www.alibaba.com', name_elem['href'])
            
            # Country (often in supplier info)
            country_elem = listing.find('span', class_=['country', 'location'])
            if country_elem:
                company['country'] = country_elem.get_text().strip()
            
            return company if company.get('company_name') else None
            
        except Exception:
            return None
    
    def _extract_indiamart_company(self, listing) -> Dict:
        """Extract company info from IndiaMART listing"""
        company = {}
        
        try:
            # Company name
            name_elem = listing.find('a', class_=['company-name', 'cmp-name'])
            if name_elem:
                company['company_name'] = name_elem.get_text().strip()
            
            # Location
            location_elem = listing.find('div', class_=['location', 'loc'])
            if location_elem:
                company['address'] = location_elem.get_text().strip()
                company['country'] = 'India'  # IndiaMART is India-focused
            
            # Website/profile
            if name_elem and name_elem.get('href'):
                company['website'] = urljoin('https://www.indiamart.com', name_elem['href'])
            
            return company if company.get('company_name') else None
            
        except Exception:
            return None
    
    def _extract_made_in_china_company(self, listing) -> Dict:
        """Extract company info from Made-in-China listing"""
        company = {}
        
        try:
            # Company name (often in supplier info)
            name_elem = listing.find('a', class_=['supplier-name', 'company'])
            if name_elem:
                company['company_name'] = name_elem.get_text().strip()
            
            # Country is typically China
            company['country'] = 'China'
            
            # Website/profile
            if name_elem and name_elem.get('href'):
                company['website'] = urljoin('https://www.made-in-china.com', name_elem['href'])
            
            return company if company.get('company_name') else None
            
        except Exception:
            return None
    
    def _extract_global_sources_company(self, listing) -> Dict:
        """Extract company info from Global Sources listing"""
        company = {}
        
        try:
            # Company name
            name_elem = listing.find('a', class_=['company-name', 'supplier'])
            if name_elem:
                company['company_name'] = name_elem.get_text().strip()
            
            # Location/country
            location_elem = listing.find('span', class_=['country', 'location'])
            if location_elem:
                company['country'] = location_elem.get_text().strip()
            
            # Website/profile
            if name_elem and name_elem.get('href'):
                company['website'] = urljoin('https://www.globalsources.com', name_elem['href'])
            
            return company if company.get('company_name') else None
            
        except Exception:
            return None
    
    def _extract_companies_from_text(self, text: str, base_url: str) -> List[Dict]:
        """Extract company information from plain text"""
        companies = []
        
        # Use existing company extraction logic from main scraper
        from scraper import TurmericScraper
        temp_scraper = TurmericScraper()
        
        extracted_companies = temp_scraper.extract_company_info(text, base_url)
        
        return extracted_companies
    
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
                'legal': info['legal']
            }
            for key, info in self.legal_sources.items()
        }