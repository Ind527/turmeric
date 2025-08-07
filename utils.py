import re
import json
import os
from urllib.parse import urlparse
from typing import Dict, Optional, Tuple
import requests
import logging

try:
    from email_validator import validate_email as email_validate, EmailNotValidError
    EMAIL_VALIDATOR_AVAILABLE = True
except ImportError:
    EMAIL_VALIDATOR_AVAILABLE = False

try:
    import phonenumbers
    from phonenumbers import PhoneNumberFormat, NumberParseException
    PHONE_VALIDATOR_AVAILABLE = True
except ImportError:
    PHONE_VALIDATOR_AVAILABLE = False

def validate_url(url: str) -> Tuple[bool, str]:
    """Validate if a string is a proper URL and check if it's accessible"""
    if not url or not isinstance(url, str):
        return False, "URL kosong"
    
    # Clean URL
    url = url.strip()
    
    # Add protocol if missing
    if not url.startswith(('http://', 'https://')):
        if url.startswith('www.'):
            url = 'https://' + url
        elif '.' in url:
            url = 'https://' + url
        else:
            return False, "URL tidak valid - tidak mengandung domain"
    
    # Parse URL
    try:
        result = urlparse(url)
        if not all([result.scheme, result.netloc]):
            return False, "Format URL tidak valid"
        
        # Check for valid scheme
        if result.scheme not in ['http', 'https']:
            return False, "Protocol URL harus http atau https"
        
        # Check domain format
        domain = result.netloc.lower()
        if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain):
            return False, "Format domain tidak valid"
        
        return True, f"URL format valid: {url}"
        
    except Exception as e:
        return False, f"Error parsing URL: {str(e)}"

def validate_email(email: str) -> Tuple[bool, str]:
    """Validate if a string is a proper email address"""
    if not email or not isinstance(email, str):
        return False, "Email kosong atau tidak valid"
    
    # Basic format check first
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, "Format email tidak valid"
    
    # Advanced validation if library available
    if EMAIL_VALIDATOR_AVAILABLE:
        try:
            validated_email = email_validate(email)
            return True, "Email valid dan dapat dijangkau"
        except EmailNotValidError as e:
            return False, f"Email tidak valid: {str(e)}"
    
    # Check for common invalid patterns
    invalid_patterns = [
        r'\.{2,}',  # Multiple dots
        r'^\..*',   # Starting with dot
        r'.*\.$',   # Ending with dot
        r'@.*@',    # Multiple @ symbols
    ]
    
    for pattern in invalid_patterns:
        if re.search(pattern, email):
            return False, "Format email memiliki karakter tidak valid"
    
    return True, "Email format valid"

def validate_phone(phone: str, country_code: str = None) -> Tuple[bool, str]:
    """Validate if a string is a proper phone number"""
    if not phone or not isinstance(phone, str):
        return False, "Nomor telepon kosong"
    
    # Clean the phone number
    cleaned = re.sub(r'[^\d+]', '', phone.strip())
    
    if not cleaned:
        return False, "Nomor telepon tidak mengandung digit"
    
    # Advanced validation if library available
    if PHONE_VALIDATOR_AVAILABLE:
        try:
            # Try to parse with country if provided
            if country_code:
                parsed = phonenumbers.parse(phone, country_code)
            else:
                # Try to parse as international number
                parsed = phonenumbers.parse(phone, None)
            
            # Check if number is valid
            if phonenumbers.is_valid_number(parsed):
                formatted = phonenumbers.format_number(parsed, PhoneNumberFormat.INTERNATIONAL)
                return True, f"Nomor telepon valid: {formatted}"
            else:
                return False, "Nomor telepon tidak valid untuk negara tersebut"
                
        except NumberParseException as e:
            # Fall back to basic validation
            pass
    
    # Basic validation - check digit count
    digit_count = len(re.sub(r'[^\d]', '', cleaned))
    
    if digit_count < 7:
        return False, "Nomor telepon terlalu pendek (minimal 7 digit)"
    elif digit_count > 15:
        return False, "Nomor telepon terlalu panjang (maksimal 15 digit)"
    
    # Check for valid international format
    if cleaned.startswith('+'):
        if digit_count < 10:
            return False, "Nomor internasional terlalu pendek"
        return True, "Format nomor internasional valid"
    
    # Check for valid local format
    if digit_count >= 10:
        return True, "Format nomor lokal valid"
    
    return False, "Format nomor telepon tidak dikenali"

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

def validate_company_data(company: Dict) -> Tuple[Dict, Dict]:
    """
    Validate company data and return validation results
    
    Returns:
        Tuple of (validated_company_data, validation_results)
    """
    validation_results = {
        'overall_valid': True,
        'email_valid': False,
        'phone_valid': False,
        'website_valid': False,
        'validation_details': {}
    }
    
    validated_company = company.copy()
    
    # Validate email
    if company.get('email'):
        email_valid, email_msg = validate_email(company['email'])
        validation_results['email_valid'] = email_valid
        validation_results['validation_details']['email'] = email_msg
        if not email_valid:
            validation_results['overall_valid'] = False
    else:
        validation_results['validation_details']['email'] = "Email tidak tersedia"
    
    # Validate phone
    if company.get('phone'):
        # Try to get country code from company data
        country_code = None
        if company.get('country'):
            country_mapping = {
                'india': 'IN', 'united states': 'US', 'usa': 'US', 
                'canada': 'CA', 'germany': 'DE', 'australia': 'AU',
                'china': 'CN', 'vietnam': 'VN', 'thailand': 'TH',
                'myanmar': 'MM', 'united kingdom': 'GB', 'uk': 'GB'
            }
            country_code = country_mapping.get(company['country'].lower())
        
        phone_valid, phone_msg = validate_phone(company['phone'], country_code)
        validation_results['phone_valid'] = phone_valid
        validation_results['validation_details']['phone'] = phone_msg
        if not phone_valid:
            validation_results['overall_valid'] = False
    else:
        validation_results['validation_details']['phone'] = "Nomor telepon tidak tersedia"
    
    # Validate website
    if company.get('website'):
        website_valid, website_msg = validate_url(company['website'])
        validation_results['website_valid'] = website_valid
        validation_results['validation_details']['website'] = website_msg
        if not website_valid:
            validation_results['overall_valid'] = False
        else:
            # Update company website with cleaned URL
            validated_company['website'] = website_msg.split(': ', 1)[1] if ': ' in website_msg else company['website']
    else:
        validation_results['validation_details']['website'] = "Website tidak tersedia"
    
    # Add validation score
    valid_fields = sum([
        validation_results['email_valid'],
        validation_results['phone_valid'], 
        validation_results['website_valid']
    ])
    total_fields = 3
    validation_results['validation_score'] = int((valid_fields / total_fields) * 100)
    
    # Add validation status
    if validation_results['validation_score'] >= 100:
        validation_results['status'] = 'Sempurna'
        validation_results['status_color'] = 'green'
    elif validation_results['validation_score'] >= 67:
        validation_results['status'] = 'Baik'
        validation_results['status_color'] = 'orange'
    elif validation_results['validation_score'] >= 33:
        validation_results['status'] = 'Cukup'
        validation_results['status_color'] = 'yellow'
    else:
        validation_results['status'] = 'Buruk'
        validation_results['status_color'] = 'red'
    
    # Add to company data
    validated_company['validation_results'] = validation_results
    
    return validated_company, validation_results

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
