"""
Helper functions for Local Business Scraper
"""

import logging
import re
from typing import Optional, Tuple


def setup_logging(log_file: str = 'scraper.log', level: str = 'INFO') -> logging.Logger:
    """
    Setup logging configuration
    
    Args:
        log_file: Path to log file
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
    Returns:
        Logger instance
    """
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger('LocalBusinessScraper')


def validate_query(query: str) -> Tuple[bool, Optional[str]]:
    """
    Validate search query
    
    Args:
        query: Search query string
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not query or not query.strip():
        return False, "Query cannot be empty"
    
    if len(query.strip()) < 3:
        return False, "Query must be at least 3 characters long"
    
    if len(query.strip()) > 200:
        return False, "Query is too long (max 200 characters)"
    
    # Check for potentially dangerous patterns
    dangerous_patterns = [
        r'<script>',
        r'javascript:',
        r'on\w+\s*=',
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, query, re.IGNORECASE):
            return False, "Query contains invalid characters"
    
    return True, None


def parse_query(query: str) -> Tuple[str, Optional[str]]:
    """
    Parse query to extract business type and location
    
    Args:
        query: Search query (e.g., "restaurants in Jakarta")
        
    Returns:
        Tuple of (business_type, location)
    """
    # Try to split by common separators
    separators = [' in ', ' at ', ' near ']
    
    for separator in separators:
        if separator in query.lower():
            parts = query.split(separator, 1)
            if len(parts) == 2:
                return parts[0].strip(), parts[1].strip()
    
    # If no separator found, treat entire query as business type
    return query.strip(), None


def clean_text(text: str) -> str:
    """
    Clean and normalize text
    
    Args:
        text: Raw text string
        
    Returns:
        Cleaned text string
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Remove special characters that might cause issues
    text = text.replace('\n', ' ').replace('\r', ' ')
    
    return text.strip()


def format_phone_number(phone: str, country_code: str = 'US') -> str:
    """
    Format phone number
    
    Args:
        phone: Raw phone number string
        country_code: Country code for formatting
        
    Returns:
        Formatted phone number
    """
    if not phone:
        return ""
    
    # Remove all non-digit characters except +
    digits = re.sub(r'[^\d+]', '', phone)
    
    return digits
