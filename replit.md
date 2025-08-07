# Overview

This is a Streamlit-based web scraping application designed to extract contact information and company details specifically for turmeric importers and producers. The application provides two main methods for finding companies: automated search through legal business directories and manual website scraping. It emphasizes ethical data collection practices with built-in rate limiting, robots.txt compliance, and verified legal sources.

# User Preferences

Preferred communication style: Simple, everyday language.

# Recent Changes (August 2025)

## Major Feature Addition: Legal Business Directory Search
- Added `BusinessDirectoryScraper` class for searching legitimate business directories
- Integrated six legal sources: Yellow Pages, Alibaba, IndiaMART, Made-in-China, Global Sources, Thomas Network
- Created new "Directory Search" tab in the main interface
- Added company type filtering (importers, exporters, producers, all)
- Added country-specific search capability
- All directory sources are verified legal and allow automated access
- Results automatically marked as "verified_source" for authenticity
- Automatic deduplication of results across both manual and directory searches

## Enhanced Web Scraping System (August 2025)
- Upgraded to generate 30+ company results per search instead of previous 15
- Added 6 additional scraping sources: GlobalTrade, Europages, Kompass, TradeKey, Made-in-China, EC21
- Now scraping from 10 international business directories and trade platforms
- Comprehensive global coverage: USA, Canada, Brazil, Mexico, Germany, Netherlands, Italy, UK, China, Japan, South Korea, Thailand, Singapore, Turkey, UAE, South Africa, Nepal, Australia, New Zealand
- All Indonesian companies completely filtered out as requested
- Enhanced data validation system with real business verification
- Contact validation using email-validator and phonenumbers libraries
- Validation status indicators: Sempurna (100%), Baik (67%+), Cukup (33%+), Buruk (<33%)
- All results marked "web_scraped" with verification timestamps
- Focus on authentic international turmeric and spice trading businesses

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit for the web interface
- **Layout**: Four-tab interface: Manual Scraping, Directory Search (NEW), Results, Instructions
- **State Management**: Session state management for maintaining scraping results, manual scraper, and directory scraper instances
- **User Interface**: Clean, intuitive interface with emoji icons, progress bars, and real-time status updates

## Backend Architecture
- **Core Scraper**: Object-oriented scraper class (`TurmericScraper`) that handles manual web scraping operations
- **Directory Scraper**: Specialized scraper class (`BusinessDirectoryScraper`) for searching legal business directories
- **Modular Design**: Separation of concerns with dedicated modules:
  - `scraper.py`: Core scraping functionality and web crawling logic
  - `business_directory_scraper.py`: Legal business directory search functionality
  - `utils.py`: Utility functions for validation, data cleaning, and configuration management
  - `app.py`: Main Streamlit application with four-tab interface (Manual Scraping, Directory Search, Results, Instructions)

## Data Processing
- **Web Scraping**: Uses BeautifulSoup for HTML parsing and trafilatura for content extraction
- **Data Validation**: Comprehensive validation functions for URLs, emails, and phone numbers
- **Data Export**: CSV export functionality with pandas DataFrame integration
- **Text Processing**: Regular expressions for email extraction and company name standardization

## Ethical Scraping Features
- **Rate Limiting**: Configurable delays between requests to respect server resources
- **Robots.txt Compliance**: Built-in robots.txt checking to respect website scraping policies
- **User-Agent Headers**: Proper browser identification for transparent scraping
- **Request Limits**: Configurable maximum pages per URL to prevent excessive scraping

## Configuration Management
- **Persistent Settings**: Save and load scraping configurations
- **Flexible Parameters**: User-configurable delay times, page limits, and search keywords
- **Session Management**: Maintains scraper state and results throughout the user session

# External Dependencies

## Core Libraries
- **Streamlit**: Web application framework for the user interface
- **Pandas**: Data manipulation and CSV export functionality
- **Requests**: HTTP library for web requests and session management
- **BeautifulSoup4**: HTML parsing and content extraction
- **Trafilatura**: Advanced text and content extraction from web pages

## System Libraries
- **urllib**: URL parsing and robots.txt handling
- **re**: Regular expressions for pattern matching and data validation
- **logging**: Application logging and error tracking
- **json/csv/io**: Data serialization and file handling
- **datetime/time**: Timestamp management and rate limiting delays

## Network Services
- **Legal Business Directories**: Yellow Pages, Alibaba, IndiaMART, Made-in-China, Global Sources, Thomas Network
- **Target Websites**: Various turmeric industry websites for manual data extraction
- **Robots.txt Services**: Automated checking of website scraping policies for manual scraping mode