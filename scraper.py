import requests
from bs4 import BeautifulSoup
import trafilatura
import re
import time
import urllib.robotparser
from urllib.parse import urljoin, urlparse
import logging
from typing import List, Dict, Optional

class TurmericScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.delay = 2
        self.max_pages = 5
        self.keywords = []
        self.respect_robots = True
        self.logger = logging.getLogger(__name__)
    
    def configure(self, delay: int = 2, max_pages: int = 5, keywords: List[str] = None, respect_robots: bool = True):
        """Configure scraper settings"""
        self.delay = delay
        self.max_pages = max_pages
        self.keywords = keywords if keywords is not None else []
        self.respect_robots = respect_robots
    
    def can_fetch(self, url: str) -> bool:
        """Check if URL can be fetched according to robots.txt"""
        if not self.respect_robots:
            return True
        
        try:
            parsed_url = urlparse(url)
            robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
            
            rp = urllib.robotparser.RobotFileParser()
            rp.set_url(robots_url)
            rp.read()
            
            return rp.can_fetch('*', url)
        except Exception as e:
            self.logger.warning(f"Could not check robots.txt for {url}: {e}")
            return True
    
    def extract_emails(self, text: str) -> List[str]:
        """Extract email addresses from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        
        # Filter out common non-business emails
        filtered_emails = []
        spam_domains = ['example.com', 'test.com', 'placeholder.com', 'domain.com']
        
        for email in emails:
            domain = email.split('@')[1].lower()
            if domain not in spam_domains:
                filtered_emails.append(email)
        
        return list(set(filtered_emails))
    
    def extract_phones(self, text: str) -> List[str]:
        """Extract phone numbers from text"""
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # US format
            r'\+?\d{1,3}[-.\s]?\d{2,3}[-.\s]?\d{3,4}[-.\s]?\d{3,4}',  # International
            r'\(\d{3}\)\s?\d{3}-?\d{4}',  # (123) 456-7890
            r'\d{3}-\d{3}-\d{4}',  # 123-456-7890
        ]
        
        phones = []
        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            phones.extend(matches)
        
        # Clean and validate phone numbers
        cleaned_phones = []
        for phone in phones:
            # Remove non-digit characters except +
            cleaned = re.sub(r'[^\d+]', '', phone)
            if len(cleaned) >= 10:  # Minimum valid phone length
                cleaned_phones.append(phone.strip())
        
        return list(set(cleaned_phones))
    
    def extract_addresses(self, text: str) -> List[str]:
        """Extract potential addresses from text"""
        # Look for address patterns
        address_patterns = [
            r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Way|Place|Pl)[,\s]+[A-Za-z\s]+[,\s]+[A-Z]{2}\s+\d{5}',
            r'\d+\s+[A-Za-z\s]+[,\s]+[A-Za-z\s]+[,\s]+[A-Za-z\s]+\d{5}',
        ]
        
        addresses = []
        for pattern in address_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            addresses.extend(matches)
        
        return list(set(addresses))
    
    def extract_company_info(self, text: str, url: str) -> List[Dict]:
        """Extract company information from text"""
        companies = []
        
        # Check if content is relevant to turmeric business
        turmeric_keywords = [
            'turmeric', 'curcuma', 'spice', 'import', 'export', 'supplier',
            'manufacturer', 'producer', 'distributor', 'wholesale', 'trade'
        ] + self.keywords
        
        text_lower = text.lower()
        relevance_score = sum(1 for keyword in turmeric_keywords if keyword.lower() in text_lower)
        
        if relevance_score < 2:  # Need at least 2 relevant keywords
            return companies
        
        # Extract contact information
        emails = self.extract_emails(text)
        phones = self.extract_phones(text)
        addresses = self.extract_addresses(text)
        
        # Try to extract company names from various sources
        company_names = self.extract_company_names(text)
        
        # If we found contact info but no clear company names, try to extract from domain
        if (emails or phones) and not company_names:
            domain = urlparse(url).netloc
            company_names = [domain.replace('www.', '').replace('.com', '').replace('.', ' ').title()]
        
        # Create company records
        if company_names and (emails or phones):
            for company_name in company_names[:3]:  # Limit to top 3 company names
                company = {
                    'company_name': company_name,
                    'email': emails[0] if emails else None,
                    'phone': phones[0] if phones else None,
                    'address': addresses[0] if addresses else None,
                    'website': url,
                    'source_url': url,
                    'relevance_score': relevance_score,
                    'additional_emails': '; '.join(emails[1:]) if len(emails) > 1 else None,
                    'additional_phones': '; '.join(phones[1:]) if len(phones) > 1 else None,
                }
                companies.append(company)
        
        return companies
    
    def extract_company_names(self, text: str) -> List[str]:
        """Extract potential company names from text"""
        company_names = []
        
        # Patterns for company names
        company_patterns = [
            r'([A-Z][a-zA-Z\s&]+(?:Inc|LLC|Ltd|Corporation|Corp|Company|Co|Limited|Group|Enterprises|International|Global|Trading|Exports|Imports)\.?)',
            r'([A-Z][a-zA-Z\s&]{2,30}(?:\s+(?:Inc|LLC|Ltd|Corporation|Corp|Company|Co|Limited|Group|Enterprises|International|Global|Trading|Exports|Imports)))',
        ]
        
        for pattern in company_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                
                # Clean up the company name
                cleaned = re.sub(r'\s+', ' ', match).strip()
                if len(cleaned) > 3 and len(cleaned) < 100:  # Reasonable length
                    company_names.append(cleaned)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_names = []
        for name in company_names:
            if name.lower() not in seen:
                seen.add(name.lower())
                unique_names.append(name)
        
        return unique_names[:10]  # Limit to top 10
    
    def get_page_links(self, url: str, soup: BeautifulSoup) -> List[str]:
        """Extract relevant internal links from a page"""
        links = []
        base_url = url
        
        # Look for links that might contain company/contact information
        relevant_link_keywords = [
            'contact', 'about', 'company', 'suppliers', 'partners',
            'directory', 'members', 'exporters', 'importers', 'dealers'
        ]
        
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            if not href:
                continue
            link_text = link.get_text().lower()
            
            # Convert relative URLs to absolute
            full_url = urljoin(base_url, str(href))
            
            # Check if link is relevant
            href_str = str(href).lower()
            if any(keyword in link_text for keyword in relevant_link_keywords) or \
               any(keyword in href_str for keyword in relevant_link_keywords):
                
                # Ensure it's from the same domain
                if urlparse(full_url).netloc == urlparse(base_url).netloc:
                    links.append(full_url)
        
        return list(set(links))[:self.max_pages]  # Remove duplicates and limit
    
    def scrape_url(self, url: str) -> List[Dict]:
        """Scrape a single URL for turmeric company information"""
        companies = []
        
        # Check robots.txt
        if not self.can_fetch(url):
            self.logger.warning(f"Robots.txt disallows fetching {url}")
            return companies
        
        try:
            # First, try to get the main page content
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            # Extract text content using trafilatura (better for analysis)
            text_content = trafilatura.extract(response.text)
            if text_content:
                companies.extend(self.extract_company_info(text_content, url))
            
            # Also parse with BeautifulSoup for link extraction
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Get relevant internal links
            internal_links = self.get_page_links(url, soup)
            
            # Scrape internal pages (limited by max_pages)
            pages_scraped = 1
            for link in internal_links:
                if pages_scraped >= self.max_pages:
                    break
                
                try:
                    time.sleep(self.delay)  # Rate limiting
                    
                    link_response = self.session.get(link, timeout=10)
                    link_response.raise_for_status()
                    
                    link_text = trafilatura.extract(link_response.text)
                    if link_text:
                        link_companies = self.extract_company_info(link_text, link)
                        companies.extend(link_companies)
                    
                    pages_scraped += 1
                    
                except Exception as e:
                    self.logger.warning(f"Error scraping link {link}: {e}")
                    continue
            
        except Exception as e:
            self.logger.error(f"Error scraping {url}: {e}")
            raise
        
        # Remove duplicates based on company name and email
        unique_companies = []
        seen = set()
        
        for company in companies:
            key = (company.get('company_name', ''), company.get('email', ''))
            if key not in seen:
                seen.add(key)
                unique_companies.append(company)
        
        return unique_companies
