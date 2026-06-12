"""
Yelp Scraper for Local Business Scraper

Note: This is a basic implementation. Yelp has anti-scraping measures,
so use responsibly and consider using the official Yelp API for production.
"""

import time
import re
from typing import List, Dict
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import logging

from .base import BaseScraper


class YelpScraper(BaseScraper):
    """Scraper for Yelp business information"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.base_url = "https://www.yelp.com/search?find_desc="
    
    def get_source_name(self) -> str:
        return "Yelp"
    
    def scrape(self, query: str, limit: int = None) -> List[Dict]:
        """
        Scrape business information from Yelp
        
        Args:
            query: Search query (e.g., "restaurants in Jakarta")
            limit: Maximum number of results to return
            
        Returns:
            List of dictionaries containing business information
        """
        if limit is None:
            from config import DEFAULT_LIMIT
            limit = DEFAULT_LIMIT
        
        results = []
        
        try:
            self.setup_driver()
            
            # Parse query to separate business type and location
            parts = query.lower().split(' in ')
            if len(parts) == 2:
                business_type = parts[0].replace(' ', '+')
                location = parts[1].replace(' ', '+')
                url = f"{self.base_url}{business_type}&find_loc={location}"
            else:
                url = f"{self.base_url}{query.replace(' ', '+')}"
            
            self.driver.get(url)
            
            # Wait for page to load
            time.sleep(5)
            
            # Scroll to load more results
            self._scroll_to_load_results()
            
            # Find business listings
            businesses = self._extract_businesses(limit)
            
            self.logger.info(f"Found {len(businesses)} businesses")
            return businesses
            
        except Exception as e:
            self.logger.error(f"Error during scraping: {str(e)}")
            return results
        finally:
            self.close_driver()
    
    def _scroll_to_load_results(self, scroll_times: int = 3):
        """Scroll down to load more results"""
        try:
            for i in range(scroll_times):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                self.logger.info(f"Scroll {i+1}/{scroll_times}")
                
        except Exception as e:
            self.logger.warning(f"Scroll error: {str(e)}")
    
    def _extract_businesses(self, limit: int) -> List[Dict]:
        """Extract business information from search results"""
        businesses = []
        
        try:
            # Wait for business listings to appear
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'li[data-testid="search-result"]'))
            )
            
            # Find all business listings
            business_listings = self.driver.find_elements(By.CSS_SELECTOR, 'li[data-testid="search-result"]')
            
            for listing in business_listings[:limit]:
                try:
                    business_data = self._extract_business_from_listing(listing)
                    
                    if business_data and business_data.get('name'):
                        businesses.append(business_data)
                    
                    if len(businesses) >= limit:
                        break
                        
                except Exception as e:
                    self.logger.warning(f"Error extracting business: {str(e)}")
                    continue
                    
        except TimeoutException:
            self.logger.warning("Timeout waiting for business listings")
        except Exception as e:
            self.logger.error(f"Error in extraction: {str(e)}")
        
        return businesses
    
    def _extract_business_from_listing(self, listing) -> Dict:
        """Extract business information from a listing element"""
        data = {
            'source': self.get_source_name(),
            'name': None,
            'address': None,
            'phone': None,
            'rating': None,
            'review_count': None,
            'category': None,
            'website': None,
            'hours': None,
            'latitude': None,
            'longitude': None,
            'url': None,
            'price_range': None
        }
        
        try:
            # Extract name and URL
            try:
                name_elem = listing.find_element(By.CSS_SELECTOR, 'h2 a')
                data['name'] = name_elem.text.strip()
                data['url'] = name_elem.get_attribute('href')
                if data['url'] and not data['url'].startswith('http'):
                    data['url'] = f"https://www.yelp.com{data['url']}"
            except:
                pass
            
            # Extract rating
            try:
                rating_elem = listing.find_element(By.CSS_SELECTOR, '[role="img"][aria-label*="star"]')
                rating_text = rating_elem.get_attribute('aria-label')
                if rating_text:
                    match = re.search(r'(\d+\.?\d*)', rating_text)
                    if match:
                        data['rating'] = float(match.group(1))
            except:
                pass
            
            # Extract review count
            try:
                review_elem = listing.find_element(By.CSS_SELECTOR, 'span[data-testid="review-count"]')
                review_text = review_elem.text.strip()
                match = re.search(r'(\d+)', review_text.replace(',', ''))
                if match:
                    data['review_count'] = int(match.group(1))
            except:
                pass
            
            # Extract price range
            try:
                price_elem = listing.find_element(By.CSS_SELECTOR, 'span[data-testid="price-filter"]')
                data['price_range'] = price_elem.text.strip()
            except:
                pass
            
            # Extract category
            try:
                category_elem = listing.find_element(By.CSS_SELECTOR, 'a[href*="cfl="]')
                data['category'] = category_elem.text.strip()
            except:
                pass
            
            # Extract address
            try:
                address_elem = listing.find_element(By.CSS_SELECTOR, 'address')
                data['address'] = address_elem.text.strip().replace('\n', ', ')
            except:
                pass
                
        except Exception as e:
            self.logger.warning(f"Error extracting details: {str(e)}")
        
        return data
