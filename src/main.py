from apify import Actor
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.options import Options
import json
import time
import random
import re
from datetime import datetime

class GoogleMapsScraperError(Exception):
    """Custom exception for scraper errors"""
    pass

class GoogleMapsScraper:
    def __init__(self, headless=True):
        """Initialize the scraper with Chrome options"""
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15'
        ]
        self.headless = headless
        self.driver = None
        
    def setup_driver(self):
        """Setup Chrome driver with anti-detection measures"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless=new')
        
        # Anti-detection measures
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Random user agent
        user_agent = random.choice(self.user_agents)
        chrome_options.add_argument(f'user-agent={user_agent}')
        
        # Window size
        chrome_options.add_argument('--window-size=1920,1080')
        
        self.driver = webdriver.Chrome(options=chrome_options)
        
        # Execute CDP commands to hide automation
        self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {
            "userAgent": user_agent
        })
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return self.driver
    
    def random_delay(self, min_seconds=2, max_seconds=5):
        """Add random delay to mimic human behavior"""
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def scroll_results(self, scrollable_element):
        """Scroll through the results panel to load all businesses"""
        Actor.log.info("Scrolling through results to load all businesses...")
        
        last_height = self.driver.execute_script(
            "return arguments[0].scrollHeight", scrollable_element
        )
        
        scroll_attempts = 0
        max_scrolls = 20
        
        while scroll_attempts < max_scrolls:
            # Scroll down
            self.driver.execute_script(
                "arguments[0].scrollTo(0, arguments[0].scrollHeight)", 
                scrollable_element
            )
            
            self.random_delay(1, 2)
            
            # Calculate new scroll height
            new_height = self.driver.execute_script(
                "return arguments[0].scrollHeight", scrollable_element
            )
            
            if new_height == last_height:
                Actor.log.info("Reached end of results")
                break
                
            last_height = new_height
            scroll_attempts += 1
            
            Actor.log.info(f"Scroll attempt {scroll_attempts}/{max_scrolls}")
    
    def extract_business_details(self, business_element):
        """Extract details from a single business listing"""
        try:
            business_element.click()
            self.random_delay(2, 4)
            
            business_data = {
                'business_name': None,
                'address': None,
                'phone_number': None,
                'website': None,
                'business_start_date': None,
                'extracted_at': datetime.now().isoformat()
            }
            
            # Extract business name
            try:
                name_element = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "h1.DUwDvf"))
                )
                business_data['business_name'] = name_element.text.strip()
            except Exception as e:
                Actor.log.warning(f"Could not extract business name: {str(e)}")
            
            # Extract address
            try:
                address_button = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id='address']")
                business_data['address'] = address_button.get_attribute('aria-label').replace('Address: ', '')
            except:
                try:
                    address_elements = self.driver.find_elements(By.CSS_SELECTOR, "div[data-item-id='address'] div.Io6YTe")
                    if address_elements:
                        business_data['address'] = address_elements[0].text.strip()
                except Exception as e:
                    Actor.log.warning(f"Could not extract address: {str(e)}")
            
            # Extract phone number
            try:
                phone_button = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id^='phone:tel:']")
                phone_text = phone_button.get_attribute('aria-label')
                business_data['phone_number'] = phone_text.replace('Phone: ', '').strip()
            except:
                try:
                    phone_elements = self.driver.find_elements(By.CSS_SELECTOR, "div[data-item-id^='phone'] div.Io6YTe")
                    if phone_elements:
                        business_data['phone_number'] = phone_elements[0].text.strip()
                except Exception as e:
                    Actor.log.warning(f"Could not extract phone number: {str(e)}")
            
            # Extract website
            try:
                website_link = self.driver.find_element(By.CSS_SELECTOR, "a[data-item-id='authority']")
                business_data['website'] = website_link.get_attribute('href')
            except Exception as e:
                Actor.log.warning(f"Could not extract website: {str(e)}")
            
            # Extract business start date / founded year
            try:
                # Look for "In business since" or similar text
                info_elements = self.driver.find_elements(By.CSS_SELECTOR, "div.LTs0Rc span")
                for element in info_elements:
                    text = element.text.strip()
                    if 'year' in text.lower() or 'business' in text.lower() or re.search(r'\b(19|20)\d{2}\b', text):
                        business_data['business_start_date'] = text
                        break
            except Exception as e:
                Actor.log.warning(f"Could not extract business start date: {str(e)}")
            
            return business_data
            
        except Exception as e:
            Actor.log.error(f"Error extracting business details: {str(e)}")
            return None
    
    def validate_business_data(self, data):
        """Validate extracted business data"""
        if not data:
            return False
        
        # At minimum, we should have a business name
        if not data.get('business_name'):
            Actor.log.warning("Invalid data: missing business name")
            return False
        
        # Validate phone number format if present
        if data.get('phone_number'):
            phone = re.sub(r'\D', '', data['phone_number'])
            if len(phone) < 7:
                Actor.log.warning(f"Suspicious phone number: {data['phone_number']}")
        
        # Validate website URL if present
        if data.get('website'):
            if not data['website'].startswith(('http://', 'https://')):
                Actor.log.warning(f"Invalid website URL: {data['website']}")
        
        return True
    
    def scrape(self, search_url):
        """Main scraping method"""
        businesses = []
        
        try:
            Actor.log.info(f"Navigating to: {search_url}")
            self.driver.get(search_url)
            self.random_delay(3, 5)
            
            # Wait for results to load
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='feed']"))
                )
            except TimeoutException:
                raise GoogleMapsScraperError("Results panel did not load in time")
            
            # Find the scrollable results container
            scrollable_div = self.driver.find_element(By.CSS_SELECTOR, "div[role='feed']")
            
            # Scroll to load all results
            self.scroll_results(scrollable_div)
            
            # Get all business listings
            business_elements = self.driver.find_elements(
                By.CSS_SELECTOR, 
                "div[role='feed'] > div > div > a"
            )
            
            Actor.log.info(f"Found {len(business_elements)} business listings")
            
            for idx, business_element in enumerate(business_elements, 1):
                Actor.log.info(f"Processing business {idx}/{len(business_elements)}")
                
                try:
                    business_data = self.extract_business_details(business_element)
                    
                    if business_data and self.validate_business_data(business_data):
                        businesses.append(business_data)
                        Actor.log.info(f"Successfully extracted: {business_data['business_name']}")
                    else:
                        Actor.log.warning(f"Failed to extract or validate business {idx}")
                    
                    # Random delay between businesses
                    self.random_delay(1, 3)
                    
                except Exception as e:
                    Actor.log.error(f"Error processing business {idx}: {str(e)}")
                    continue
            
            Actor.log.info(f"Successfully scraped {len(businesses)} businesses")
            return businesses
            
        except Exception as e:
            Actor.log.error(f"Fatal error during scraping: {str(e)}")
            raise
        
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()

async def main():
    """Main Apify actor entry point"""
    async with Actor:
        Actor.log.info("Starting Google Maps Business Scraper")
        
        # Get input from Apify
        actor_input = await Actor.get_input() or {}
        search_url = actor_input.get('searchUrl', 'https://www.google.com/maps/search/Brisbane+books')
        headless = actor_input.get('headless', True)
        
        Actor.log.info(f"Search URL: {search_url}")
        Actor.log.info(f"Headless mode: {headless}")
        
        scraper = GoogleMapsScraper(headless=headless)
        
        try:
            # Setup driver
            scraper.setup_driver()
            Actor.log.info("Chrome driver initialized successfully")
            
            # Scrape businesses
            businesses = scraper.scrape(search_url)
            
            # Push results to Apify dataset
            if businesses:
                await Actor.push_data(businesses)
                Actor.log.info(f"Pushed {len(businesses)} businesses to dataset")
                
                # Also save as key-value store
                await Actor.set_value('OUTPUT', {
                    'total_businesses': len(businesses),
                    'businesses': businesses,
                    'scraped_at': datetime.now().isoformat()
                })
                
                Actor.log.info("Results saved to key-value store")
            else:
                Actor.log.warning("No businesses were scraped")
            
        except Exception as e:
            Actor.log.error(f"Actor failed with error: {str(e)}")
            raise
            
        finally:
            scraper.close()
            Actor.log.info("Browser closed, scraping completed")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
