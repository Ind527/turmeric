import streamlit as st
import pandas as pd
import csv
import io
import time
from datetime import datetime
from scraper import TurmericScraper
from utils import validate_url, save_config, load_config

# Page configuration
st.set_page_config(
    page_title="Turmeric Company Scraper",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'scraping_results' not in st.session_state:
    st.session_state.scraping_results = pd.DataFrame()
if 'scraper' not in st.session_state:
    st.session_state.scraper = TurmericScraper()

def main():
    st.title("🌱 Turmeric Company Scraper")
    st.markdown("Extract contact information and company details for turmeric importers and producers")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Scraping Configuration")
        
        # Rate limiting settings
        st.subheader("Rate Limiting")
        delay_between_requests = st.slider(
            "Delay between requests (seconds)",
            min_value=1,
            max_value=10,
            value=2,
            help="Respectful scraping with delays between requests"
        )
        
        max_pages = st.number_input(
            "Maximum pages to scrape per URL",
            min_value=1,
            max_value=50,
            value=5,
            help="Limit the number of pages to scrape"
        )
        
        # Search keywords
        st.subheader("Search Keywords")
        keywords = st.text_area(
            "Additional keywords (one per line)",
            value="turmeric import\nturmeric export\nturmeric supplier\nturmeric producer\nturmeric manufacturer\ncurcuma import\nspice import",
            help="Keywords to look for when identifying relevant companies"
        )
        
        # Save/Load configuration
        st.subheader("Configuration")
        config_name = st.text_input("Configuration name", value="default")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Save Config"):
                config = {
                    'delay': delay_between_requests,
                    'max_pages': max_pages,
                    'keywords': keywords.split('\n')
                }
                save_config(config_name, config)
                st.success("Configuration saved!")
        
        with col2:
            if st.button("Load Config"):
                config = load_config(config_name)
                if config:
                    st.success("Configuration loaded!")
                    st.rerun()
                else:
                    st.error("Configuration not found!")
    
    # Main content area
    tab1, tab2, tab3 = st.tabs(["🔍 Scraping", "📊 Results", "ℹ️ Instructions"])
    
    with tab1:
        st.header("Website Scraping")
        
        # URL input
        st.subheader("Target Websites")
        url_input_method = st.radio(
            "Choose input method:",
            ["Single URL", "Multiple URLs", "Upload URL list"]
        )
        
        urls = []
        if url_input_method == "Single URL":
            url = st.text_input(
                "Enter website URL:",
                placeholder="https://example.com",
                help="Enter a single URL to scrape"
            )
            if url and validate_url(url):
                urls = [url]
            elif url:
                st.error("Please enter a valid URL")
                
        elif url_input_method == "Multiple URLs":
            url_text = st.text_area(
                "Enter multiple URLs (one per line):",
                placeholder="https://example1.com\nhttps://example2.com",
                help="Enter multiple URLs, one per line"
            )
            if url_text:
                urls = [url.strip() for url in url_text.split('\n') if url.strip()]
                invalid_urls = [url for url in urls if not validate_url(url)]
                if invalid_urls:
                    st.error(f"Invalid URLs found: {', '.join(invalid_urls)}")
                    urls = [url for url in urls if validate_url(url)]
                    
        else:  # Upload URL list
            uploaded_file = st.file_uploader(
                "Upload a CSV file with URLs",
                type="csv",
                help="CSV file should have a column named 'url'"
            )
            if uploaded_file:
                try:
                    df = pd.read_csv(uploaded_file)
                    if 'url' in df.columns:
                        urls = df['url'].dropna().tolist()
                        urls = [url for url in urls if validate_url(url)]
                        st.success(f"Loaded {len(urls)} valid URLs")
                    else:
                        st.error("CSV file must have a 'url' column")
                except Exception as e:
                    st.error(f"Error reading CSV file: {str(e)}")
        
        # Scraping controls
        st.subheader("Scraping Controls")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            start_scraping = st.button(
                "🚀 Start Scraping",
                disabled=len(urls) == 0,
                help="Begin scraping the specified URLs"
            )
        
        with col2:
            if st.button("🧹 Clear Results"):
                st.session_state.scraping_results = pd.DataFrame()
                st.success("Results cleared!")
                st.rerun()
        
        with col3:
            respect_robots = st.checkbox(
                "Respect robots.txt",
                value=True,
                help="Check robots.txt before scraping"
            )
        
        # Scraping process
        if start_scraping and urls:
            st.session_state.scraper.configure(
                delay=delay_between_requests,
                max_pages=max_pages,
                keywords=keywords.split('\n'),
                respect_robots=respect_robots
            )
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            results_container = st.empty()
            
            all_results = []
            
            for i, url in enumerate(urls):
                status_text.text(f"Scraping {url}... ({i+1}/{len(urls)})")
                
                try:
                    results = st.session_state.scraper.scrape_url(url)
                    all_results.extend(results)
                    
                    # Update progress
                    progress = (i + 1) / len(urls)
                    progress_bar.progress(progress)
                    
                    # Show intermediate results
                    if all_results:
                        df_temp = pd.DataFrame(all_results)
                        results_container.dataframe(df_temp, use_container_width=True)
                    
                except Exception as e:
                    st.error(f"Error scraping {url}: {str(e)}")
                
                # Rate limiting
                if i < len(urls) - 1:
                    time.sleep(delay_between_requests)
            
            # Final results
            if all_results:
                st.session_state.scraping_results = pd.DataFrame(all_results)
                st.success(f"Scraping completed! Found {len(all_results)} companies.")
            else:
                st.warning("No companies found matching the criteria.")
            
            status_text.text("Scraping completed!")
    
    with tab2:
        st.header("Scraping Results")
        
        if not st.session_state.scraping_results.empty:
            df = st.session_state.scraping_results
            
            # Filtering options
            st.subheader("Filter Results")
            col1, col2 = st.columns(2)
            
            with col1:
                if 'company_name' in df.columns:
                    company_filter = st.text_input(
                        "Filter by company name:",
                        placeholder="Enter company name to filter"
                    )
                    if company_filter:
                        df = df[df['company_name'].str.contains(company_filter, case=False, na=False)]
            
            with col2:
                if 'country' in df.columns:
                    countries = df['country'].dropna().unique()
                    selected_countries = st.multiselect(
                        "Filter by country:",
                        options=countries,
                        default=countries
                    )
                    if selected_countries:
                        df = df[df['country'].isin(selected_countries)]
            
            # Display results
            st.subheader(f"Results ({len(df)} companies)")
            st.dataframe(df, use_container_width=True)
            
            # Export options
            st.subheader("Export Data")
            col1, col2 = st.columns(2)
            
            with col1:
                # CSV export
                csv_buffer = io.StringIO()
                df.to_csv(csv_buffer, index=False)
                csv_data = csv_buffer.getvalue()
                
                st.download_button(
                    label="📥 Download as CSV",
                    data=csv_data,
                    file_name=f"turmeric_companies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            with col2:
                # JSON export
                json_data = df.to_json(orient='records', indent=2)
                st.download_button(
                    label="📥 Download as JSON",
                    data=json_data,
                    file_name=f"turmeric_companies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            
            # Statistics
            st.subheader("📈 Statistics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Companies", len(df))
            
            with col2:
                if 'email' in df.columns:
                    emails_found = df['email'].notna().sum()
                    st.metric("Companies with Email", emails_found)
            
            with col3:
                if 'phone' in df.columns:
                    phones_found = df['phone'].notna().sum()
                    st.metric("Companies with Phone", phones_found)
        
        else:
            st.info("No results yet. Start scraping to see data here.")
    
    with tab3:
        st.header("📋 Instructions & Ethics")
        
        st.markdown("""
        ### How to Use This Scraper
        
        1. **Configure Settings**: Use the sidebar to set rate limiting and search keywords
        2. **Enter URLs**: Add target websites using one of the three input methods
        3. **Start Scraping**: Click the "Start Scraping" button to begin extraction
        4. **Review Results**: Check the Results tab to see extracted company information
        5. **Export Data**: Download results in CSV or JSON format
        
        ### Ethical Scraping Guidelines
        
        ⚠️ **Important**: This tool is designed for legitimate business research purposes only.
        
        **Best Practices:**
        - ✅ Respect robots.txt files (enabled by default)
        - ✅ Use reasonable delays between requests (1-10 seconds)
        - ✅ Limit the number of pages scraped per website
        - ✅ Only scrape publicly available information
        - ✅ Respect website terms of service
        - ✅ Use data responsibly and in compliance with privacy laws
        
        **Prohibited Uses:**
        - ❌ Scraping private or protected content
        - ❌ Overwhelming servers with rapid requests
        - ❌ Ignoring robots.txt restrictions
        - ❌ Using data for spam or malicious purposes
        - ❌ Violating copyright or privacy rights
        
        ### Technical Notes
        
        - The scraper looks for companies related to turmeric import/export/production
        - Contact information is extracted using pattern matching
        - Results include company names, emails, phones, addresses, and websites
        - Rate limiting is enforced to be respectful to target websites
        - Progress is shown in real-time during scraping operations
        
        ### Troubleshooting
        
        If scraping fails:
        1. Check if the URL is accessible
        2. Verify robots.txt allows scraping
        3. Increase delay between requests
        4. Check internet connectivity
        5. Some websites may block automated access
        """)

if __name__ == "__main__":
    main()
