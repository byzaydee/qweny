"""
Configuration settings for Local Business Scraper
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Browser Settings
HEADLESS = True
BROWSER_TIMEOUT = 30  # seconds
PAGE_LOAD_TIMEOUT = 60  # seconds

# Scraping Settings
DEFAULT_LIMIT = 50
MAX_RETRIES = 3
DELAY_BETWEEN_REQUESTS = 2  # seconds
USER_AGENT_ROTATION = True

# Output Settings
OUTPUT_FORMATS = ['csv', 'json', 'xlsx']
DEFAULT_OUTPUT_FORMAT = 'csv'

# API Keys (optional, for some services)
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY', '')
YELP_API_KEY = os.getenv('YELP_API_KEY', '')

# Logging
LOG_LEVEL = 'INFO'
LOG_FILE = 'scraper.log'
