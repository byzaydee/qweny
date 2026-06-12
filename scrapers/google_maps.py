"""
Google Maps Scraper for Local Business Scraper

Note: This is a basic implementation. Google Maps has anti-scraping measures,
so use responsibly and consider using the official Google Places API for production.
"""

import time
import re
from typing import List, Dict
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging

from .base import BaseScraper


class GoogleMapsScraper(BaseScraper):
    """Scraper for Google Maps business information"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.base_url = "https://www.google.com/maps/search/"
    
    def get_source_name(self) -> str:
        return "Google Maps"
    
    def scrape(self, query: str, limit: int = None) -> List[Dict]:
        """
        Scrape business information from Google Maps
        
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
            self.driver.get(f"{self.base_url}{query.replace(' ', '+')}")
            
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
    
    def _scroll_to_load_results(self, scroll_times: int = 5):
        """Scroll down to load more results"""
        try:
            sidebar = self.driver.find_element(By.CSS_SELECTOR, 'div[role="feed"]')
            
            for i in range(scroll_times):
                self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", sidebar)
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
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'a[href*="/maps/place/"]'))
            )
            
            # Find all business links
            business_links = self.driver.find_elements(By.CSS_SELECTOR, 'a[href*="/maps/place/"]')
            
            for link in business_links[:limit]:
                try:
                    # Click on business to get details
                    link.click()
                    time.sleep(2)
                    
                    business_data = self._extract_business_details()
                    
                    if business_data and business_data.get('name'):
                        businesses.append(business_data)
                    
                    if len(businesses) >= limit:
                        break
                        
                    # Go back to search results
                    self.driver.back()
                    time.sleep(2)
                    
                except Exception as e:
                    self.logger.warning(f"Error extracting business: {str(e)}")
                    continue
                    
        except TimeoutException:
            self.logger.warning("Timeout waiting for business listings")
        except Exception as e:
            self.logger.error(f"Error in extraction: {str(e)}")
        
        return businesses
    
    def _extract_business_details(self) -> Dict:
        """Extract detailed information from a business page"""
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
            'url': self.driver.current_url
        }
        
        try:
            # Extract name
            name_elem = self.driver.find_element(By.CSS_SELECTOR, 'h1[data-font-variant="display-small"]')
            data['name'] = name_elem.text.strip()
            
            # Extract rating
            try:
                rating_elem = self.driver.find_element(By.CSS_SELECTOR, 'div[role="img"][aria-label*="stars"]')
                rating_text = rating_elem.get_attribute('aria-label')
                if rating_text:
                    match = re.search(r'(\d+\.?\d*)', rating_text)
                    if match:
                        data['rating'] = float(match.group(1))
            except:
                pass
            
            # Extract address
            try:
                address_button = self.driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Address')]")
                data['address'] = address_button.get_attribute('aria-label').replace('Address, ', '')
            except:
                pass
            
            # Extract phone
            try:
                phone_button = self.driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Phone')]")
                data['phone'] = phone_button.get_attribute('aria-label').replace('Phone: ', '')
            except:
                pass
            
            # Extract website
            try:
                website_elem = self.driver.find_element(By.XPATH, "//a[contains(@href, 'http')]")
                data['website'] = website_elem.get_attribute('href')
            except:
                pass
            
            # Extract category
            try:
                category_elem = self.driver.find_element(By.CSS_SELECTOR, 'button[aria-label*="Category"]')
                data['category'] = category_elem.text.strip()
            except:
                pass
            
            # Extract coordinates from URL
            try:
                url = self.driver.current_url
                coord_match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', url)
                if coord_match:
                    data['latitude'] = float(coord_match.group(1))
                    data['longitude'] = float(coord_match.group(2))
            except:
                pass
                
        except Exception as e:
            self.logger.warning(f"Error extracting details: {str(e)}")
        
        return data
