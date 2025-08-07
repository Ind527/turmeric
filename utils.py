import re
import json
import os
from urllib.parse import urlparse
from typing import Dict, Optional

def validate_url(url: str) -> bool:
    """Validate if a string is a proper URL"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def validate_email(email: str) -> bool:
    """Validate if a string is a proper email address"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone: str) -> bool:
    """Validate if a string is a proper phone number"""
    # Remove all non-digit characters except +
    cleaned = re.sub(r'[^\d+]', '', phone)
    
    # Check if it's a valid length (10-15 digits)
    digit_count = len(re.sub(r'[^\d]', '', cleaned))
    return 10 <= digit_count <= 15

def clean_company_name(name: str) -> str:
    """Clean and standardize company name"""
    if not name:
        return ""
    
    # Remove extra whitespace
    cleaned = re.sub(r'\s+', ' ', name).strip()
    
    # Capitalize properly
    cleaned = cleaned.title()
    
    # Fix common abbreviations
    abbreviations = {
        ' Inc.': ' Inc.',
        ' Llc': ' LLC',
        ' Ltd.': ' Ltd.',
        ' Corp.': ' Corp.',
        ' Co.': ' Co.',
    }
    
    for old, new in abbreviations.items():
        cleaned = cleaned.replace(old, new)
    
    return cleaned

def extract_domain_from_email(email: str) -> str:
    """Extract domain from email address"""
    if not email or '@' not in email:
        return ""
    
    return email.split('@')[1].lower()

def get_country_from_domain(domain: str) -> Optional[str]:
    """Attempt to get country from domain TLD"""
    country_codes = {
        '.us': 'United States',
        '.uk': 'United Kingdom',
        '.ca': 'Canada',
        '.au': 'Australia',
        '.de': 'Germany',
        '.fr': 'France',
        '.it': 'Italy',
        '.es': 'Spain',
        '.nl': 'Netherlands',
        '.jp': 'Japan',
        '.kr': 'South Korea',
        '.cn': 'China',
        '.in': 'India',
        '.br': 'Brazil',
        '.mx': 'Mexico',
        '.ar': 'Argentina',
        '.cl': 'Chile',
        '.pe': 'Peru',
        '.co': 'Colombia',
        '.ve': 'Venezuela',
        '.za': 'South Africa',
        '.eg': 'Egypt',
        '.ma': 'Morocco',
        '.ng': 'Nigeria',
        '.ke': 'Kenya',
        '.th': 'Thailand',
        '.vn': 'Vietnam',
        '.my': 'Malaysia',
        '.sg': 'Singapore',
        '.id': 'Indonesia',
        '.ph': 'Philippines',
        '.pk': 'Pakistan',
        '.bd': 'Bangladesh',
        '.lk': 'Sri Lanka',
        '.tr': 'Turkey',
        '.ru': 'Russia',
        '.ua': 'Ukraine',
        '.pl': 'Poland',
        '.cz': 'Czech Republic',
        '.hu': 'Hungary',
        '.ro': 'Romania',
        '.bg': 'Bulgaria',
        '.hr': 'Croatia',
        '.rs': 'Serbia',
        '.si': 'Slovenia',
        '.sk': 'Slovakia',
        '.ee': 'Estonia',
        '.lv': 'Latvia',
        '.lt': 'Lithuania',
    }
    
    for tld, country in country_codes.items():
        if domain.endswith(tld):
            return country
    
    return None

def normalize_phone_number(phone: str) -> str:
    """Normalize phone number format"""
    if not phone:
        return ""
    
    # Remove all non-digit characters except +
    digits_only = re.sub(r'[^\d+]', '', phone)
    
    # If it starts with +, keep it
    if phone.strip().startswith('+'):
        return '+' + re.sub(r'[^\d]', '', digits_only[1:])
    
    return digits_only

def save_config(name: str, config: Dict) -> bool:
    """Save scraper configuration to file"""
    try:
        config_dir = "configs"
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)
        
        config_path = os.path.join(config_dir, f"{name}.json")
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        return True
    except Exception:
        return False

def load_config(name: str) -> Optional[Dict]:
    """Load scraper configuration from file"""
    try:
        config_path = os.path.join("configs", f"{name}.json")
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        return None
    except Exception:
        return None

def is_business_email(email: str) -> bool:
    """Check if email appears to be a business email"""
    if not email:
        return False
    
    domain = extract_domain_from_email(email)
    
    # Common personal email domains
    personal_domains = [
        'gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com',
        'aol.com', 'icloud.com', 'live.com', 'msn.com'
    ]
    
    return domain.lower() not in personal_domains

def extract_keywords_from_text(text: str, keywords: list) -> list:
    """Extract found keywords from text"""
    found_keywords = []
    text_lower = text.lower()
    
    for keyword in keywords:
        if keyword.lower() in text_lower:
            found_keywords.append(keyword)
    
    return found_keywords

def calculate_relevance_score(text: str, keywords: list) -> int:
    """Calculate relevance score based on keyword matches"""
    text_lower = text.lower()
    score = 0
    
    for keyword in keywords:
        if keyword.lower() in text_lower:
            # Count occurrences for weighted scoring
            occurrences = text_lower.count(keyword.lower())
            score += min(occurrences, 3)  # Cap at 3 points per keyword
    
    return score

def clean_text(text: str) -> str:
    """Clean and normalize text content"""
    if not text:
        return ""
    
    # Remove extra whitespace
    cleaned = re.sub(r'\s+', ' ', text).strip()
    
    # Remove special characters that might interfere with CSV
    cleaned = re.sub(r'[^\w\s@.+()-]', '', cleaned)
    
    return cleaned

def format_company_data(company_data: Dict) -> Dict:
    """Format and clean company data"""
    formatted = {}
    
    # Clean company name
    if 'company_name' in company_data:
        formatted['company_name'] = clean_company_name(company_data['company_name'])
    
    # Validate and format email
    if 'email' in company_data and company_data['email']:
        email = company_data['email'].strip()
        if validate_email(email):
            formatted['email'] = email.lower()
            formatted['is_business_email'] = is_business_email(email)
            
            # Try to extract country from email domain
            domain = extract_domain_from_email(email)
            country = get_country_from_domain(domain)
            if country:
                formatted['country'] = country
    
    # Validate and format phone
    if 'phone' in company_data and company_data['phone']:
        phone = company_data['phone'].strip()
        if validate_phone(phone):
            formatted['phone'] = normalize_phone_number(phone)
    
    # Clean address
    if 'address' in company_data and company_data['address']:
        formatted['address'] = clean_text(company_data['address'])
    
    # Copy other fields
    for key, value in company_data.items():
        if key not in formatted and value:
            formatted[key] = clean_text(str(value)) if isinstance(value, str) else value
    
    return formatted
