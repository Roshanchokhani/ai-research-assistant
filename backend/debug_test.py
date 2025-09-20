#!/usr/bin/env python3

import os
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'research_backend.settings')
django.setup()

print("=== DEBUG TEST ===")

# Test 1: Check environment variables
print(f"1. GROQ_API_KEY loaded: {bool(settings.GROQ_API_KEY)}")
if settings.GROQ_API_KEY:
    print(f"   Key starts with: {settings.GROQ_API_KEY[:20]}...")

# Test 2: Test Groq service import
try:
    from research.services import GroqService
    print("2. GroqService import: ✅ SUCCESS")
except Exception as e:
    print(f"2. GroqService import: ❌ FAILED - {e}")
    exit(1)

# Test 3: Test WebScraper import  
try:
    from research.scraping import WebScraper
    print("3. WebScraper import: ✅ SUCCESS")
except Exception as e:
    print(f"3. WebScraper import: ❌ FAILED - {e}")
    exit(1)

# Test 4: Test ResearchEngine import
try:
    from research.research_engine import ResearchEngine
    print("4. ResearchEngine import: ✅ SUCCESS")
except Exception as e:
    print(f"4. ResearchEngine import: ❌ FAILED - {e}")
    exit(1)

# Test 5: Initialize Groq service
try:
    groq_service = GroqService()
    print("5. GroqService initialization: ✅ SUCCESS")
except Exception as e:
    print(f"5. GroqService initialization: ❌ FAILED - {e}")
    exit(1)

# Test 6: Test basic Groq API call
try:
    result = groq_service.summarize_content("This is a test content for summarization.")
    print("6. Groq API test call: ✅ SUCCESS")
    print(f"   Result: {result[:100]}...")
except Exception as e:
    print(f"6. Groq API test call: ❌ FAILED - {e}")
    print("   This might be the issue!")

print("\n=== DEBUG COMPLETE ===")