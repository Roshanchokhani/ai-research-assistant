import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import logging
import time
from typing import List, Dict

logger = logging.getLogger(__name__)

class WebScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def search_google(self, query: str, num_results: int = 5) -> List[str]:
        """
        Get search results - using fallback URLs for reliable demo
        """
        logger.info(f"Searching for: {query}")
        
        # For demo purposes, return topic-relevant URLs based on query keywords
        urls = self._get_fallback_urls(query.lower(), num_results)
        
        # Try real Google search (but expect it to fail due to bot detection)
        try:
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            response = requests.get(search_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                real_urls = []
                
                # Try to extract real URLs
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    if '/url?q=' in href:
                        actual_url = href.split('/url?q=')[1].split('&')[0]
                        if actual_url.startswith('http') and self._is_valid_url(actual_url):
                            real_urls.append(actual_url)
                            if len(real_urls) >= num_results:
                                break
                
                if real_urls:
                    logger.info(f"Found {len(real_urls)} real URLs from Google")
                    return real_urls
        except Exception as e:
            logger.warning(f"Google search failed: {e}, using fallback URLs")
        
        logger.info(f"Using {len(urls)} fallback URLs")
        return urls
    
    def _get_fallback_urls(self, query: str, num_results: int) -> List[str]:
        """
        Get relevant fallback URLs based on query keywords
        """
        # Topic-based URL mapping
        url_database = {
            'renewable': [
                "https://en.wikipedia.org/wiki/Renewable_energy",
                "https://www.irena.org/Energy-Transition",
                "https://www.nrel.gov/research/",
                "https://en.wikipedia.org/wiki/Solar_energy",
                "https://en.wikipedia.org/wiki/Wind_power"
            ],
            'ai': [
                "https://en.wikipedia.org/wiki/Artificial_intelligence",
                "https://www.ibm.com/topics/artificial-intelligence",
                "https://en.wikipedia.org/wiki/Machine_learning",
                "https://www.microsoft.com/en-us/ai",
                "https://ai.google/"
            ],
            'health': [
                "https://www.who.int/",
                "https://www.cdc.gov/",
                "https://en.wikipedia.org/wiki/Health",
                "https://www.nih.gov/",
                "https://www.webmd.com/"
            ],
            'technology': [
                "https://en.wikipedia.org/wiki/Technology",
                "https://www.technologyreview.com/",
                "https://techcrunch.com/",
                "https://www.wired.com/",
                "https://arstechnica.com/"
            ],
            'climate': [
                "https://en.wikipedia.org/wiki/Climate_change",
                "https://www.ipcc.ch/",
                "https://climate.nasa.gov/",
                "https://www.epa.gov/climate-change",
                "https://www.un.org/en/climatechange/"
            ]
        }
        
        # Find matching URLs based on keywords
        selected_urls = []
        
        for keyword, urls in url_database.items():
            if keyword in query:
                selected_urls.extend(urls)
                break
        
        # Default fallback if no keywords match
        if not selected_urls:
            selected_urls = [
                "https://en.wikipedia.org/wiki/Research",
                "https://www.britannica.com/",
                "https://www.nationalgeographic.com/",
                "https://www.scientificamerican.com/",
                "https://www.bbc.com/news"
            ]
        
        return selected_urls[:num_results]
    
    def scrape_url(self, url: str) -> Dict[str, str]:
        """
        Scrape content from a single URL
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Extract title
            title = ""
            if soup.title:
                title = soup.title.string.strip()
            elif soup.find('h1'):
                title = soup.find('h1').get_text().strip()
            
            # Extract main content
            content = ""
            
            # Try to find main content areas
            main_selectors = [
                'main', 'article', '.content', '#content', 
                '.post-content', '.entry-content', '.article-body'
            ]
            
            for selector in main_selectors:
                main_element = soup.select_one(selector)
                if main_element:
                    content = main_element.get_text(separator=' ', strip=True)
                    break
            
            # Fallback to body if no main content found
            if not content:
                content = soup.get_text(separator=' ', strip=True)
            
            # Clean and limit content
            content = self._clean_text(content)[:5000]  # Limit to 5000 chars
            
            return {
                'title': title,
                'content': content,
                'url': url,
                'status': 'success'
            }
            
        except requests.RequestException as e:
            logger.error(f"Error scraping {url}: {e}")
            return {
                'title': '',
                'content': f"Failed to scrape: {str(e)}",
                'url': url,
                'status': 'error'
            }
    
    def scrape_multiple_urls(self, urls: List[str]) -> List[Dict[str, str]]:
        """
        Scrape content from multiple URLs with rate limiting
        """
        results = []
        
        for url in urls:
            result = self.scrape_url(url)
            results.append(result)
            
            # Rate limiting - be respectful to websites
            time.sleep(1)
        
        return results
    
    def research_topic(self, query: str, num_sources: int = 5) -> List[Dict[str, str]]:
        """
        Complete research pipeline: search + scrape
        """
        logger.info(f"Starting research for: {query}")
        
        # Step 1: Get search results
        urls = self.search_google(query, num_sources)
        logger.info(f"Found {len(urls)} URLs to scrape")
        
        # Step 2: Scrape all URLs
        scraped_data = self.scrape_multiple_urls(urls)
        
        # Filter out failed scrapes
        successful_scrapes = [data for data in scraped_data if data['status'] == 'success' and len(data['content']) > 100]
        
        logger.info(f"Successfully scraped {len(successful_scrapes)} sources")
        return successful_scrapes
    
    def _clean_text(self, text: str) -> str:
        """
        Clean scraped text content
        """
        # Remove extra whitespace
        import re
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # Remove common boilerplate text
        boilerplate_patterns = [
            r'cookie.*policy.*accept',
            r'subscribe.*newsletter',
            r'follow us on',
            r'share this article',
        ]
        
        for pattern in boilerplate_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        return text
    
    def _is_valid_url(self, url: str) -> bool:
        """
        Check if URL is valid for scraping
        """
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return False
        
        # Skip certain file types and domains
        skip_extensions = ['.pdf', '.doc', '.docx', '.ppt', '.zip']
        skip_domains = ['youtube.com', 'facebook.com', 'twitter.com', 'instagram.com']
        
        if any(url.lower().endswith(ext) for ext in skip_extensions):
            return False
        
        if any(domain in url.lower() for domain in skip_domains):
            return False
        
        return True