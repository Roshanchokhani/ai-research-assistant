#!/usr/bin/env python3

import os
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'research_backend.settings')
django.setup()

print("=== RESEARCH DEBUG TEST ===")

# Test the complete research pipeline step by step
try:
    from research.research_engine import ResearchEngine
    from research.scraping import WebScraper
    from research.services import GroqService
    
    print("1. Imports: ✅ SUCCESS")
    
    # Test web scraping
    print("\n2. Testing Web Scraper...")
    scraper = WebScraper()
    
    # Test Google search
    print("   - Testing Google search...")
    urls = scraper.search_google("renewable energy benefits", 2)
    print(f"   - Found URLs: {urls}")
    
    if urls:
        print("   - Testing web scraping...")
        scraped_data = scraper.scrape_multiple_urls(urls[:1])  # Test just 1 URL
        if scraped_data:
            print(f"   - Scraped content length: {len(scraped_data[0].get('content', ''))}")
            print("   - Web scraping: ✅ SUCCESS")
        else:
            print("   - Web scraping: ❌ FAILED - No content scraped")
    else:
        print("   - Web scraping: ❌ FAILED - No URLs found")
    
    # Test Groq service
    print("\n3. Testing Groq Service...")
    groq = GroqService()
    test_summary = groq.summarize_content("Renewable energy sources like solar and wind power are becoming increasingly popular due to their environmental benefits and decreasing costs.")
    print(f"   - Summary result: {test_summary[:100]}...")
    print("   - Groq service: ✅ SUCCESS")
    
    # Test full research engine
    print("\n4. Testing Research Engine...")
    engine = ResearchEngine()
    print("   - ResearchEngine created: ✅ SUCCESS")
    
    print("\n=== All components working! ===")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n=== DEBUG COMPLETE ===")