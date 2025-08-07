# Overview

This is a Streamlit-based web scraping application designed to extract contact information and company details specifically for turmeric importers and producers. The application provides a user-friendly interface for configuring scraping parameters, executing web scrapes, and managing the collected data. It focuses on respectful web scraping practices with built-in rate limiting, robots.txt compliance, and configurable search parameters.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit for the web interface
- **Layout**: Wide layout with expandable sidebar for configuration options
- **State Management**: Session state management for maintaining scraping results and scraper instances across user interactions
- **User Interface**: Clean, intuitive interface with emoji icons and markdown formatting for better user experience

## Backend Architecture
- **Core Scraper**: Object-oriented scraper class (`TurmericScraper`) that handles all web scraping operations
- **Modular Design**: Separation of concerns with dedicated modules:
  - `scraper.py`: Core scraping functionality and web crawling logic
  - `utils.py`: Utility functions for validation, data cleaning, and configuration management
  - `app.py`: Main Streamlit application and user interface logic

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
- **Target Websites**: Various turmeric industry websites for data extraction
- **Robots.txt Services**: Automated checking of website scraping policies