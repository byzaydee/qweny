"""
Base Scraper Class for Local Business Scraper
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import time
import logging
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent

import config


class BaseScraper(ABC):
    """Abstract base class for all scrapers"""
    
    def __init__(self, headless: bool = None, timeout: int = None):
        self.headless = headless if headless is not None else config.HEADLESS
        self.timeout = timeout if timeout is not None else config.BROWSER_TIMEOUT
        self.driver = None
        self.logger = logging.getLogger(self.__class__.__name__)
        self.ua = UserAgent()
        
    def setup_driver(self) -> webdriver.Chrome:
        """Setup Chrome WebDriver with appropriate options"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--window-size=1920,1080')
        
        if config.USER_AGENT_ROTATION:
            chrome_options.add_argument(f'user-agent={self.ua.random}')
        
        chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
        
        # Execute CDP command to hide automation
        self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
            'source': '''
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                })
            '''
        })
        
        self.logger.info("WebDriver initialized successfully")
        return self.driver
    
    def close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            self.logger.info("WebDriver closed")
    
    @abstractmethod
    def scrape(self, query: str, limit: int = None) -> List[Dict]:
        """
        Scrape business information based on query
        
        Args:
            query: Search query (e.g., "restaurants in Jakarta")
            limit: Maximum number of results to return
            
        Returns:
            List of dictionaries containing business information
        """
        pass
    
    @abstractmethod
    def get_source_name(self) -> str:
        """Return the name of the data source"""
        pass
    
    def delay(self, seconds: float = None):
        """Add delay between requests"""
        delay_time = seconds if seconds is not None else config.DELAY_BETWEEN_REQUESTS
        time.sleep(delay_time)
    
    def save_results(self, results: List[Dict], filename: str, format: str = 'csv'):
        """Save results to file using utils.exporter"""
        from utils.exporter import Exporter
        exporter = Exporter()
        exporter.export(results, filename, format)
        self.logger.info(f"Results saved to {filename}")
