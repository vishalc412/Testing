#!/usr/bin/env python3
"""
US Visa Slot Monitor - Delhi H1B Appointments (Selenium Version)
Uses Selenium WebDriver to bypass anti-scraping measures
Monitors https://checkvisaslots.com for H1B visa slot availability in Delhi
"""

import time
from datetime import datetime
import logging
import sys
import platform
import subprocess
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('visa_monitor_selenium.log'),
        logging.StreamHandler(sys.stdout)
    ]
)


class VisaSlotMonitorSelenium:
    def __init__(self, city="Delhi", visa_type="H1B", check_interval=120):
        """
        Initialize the visa slot monitor with Selenium

        Args:
            city (str): City to monitor (default: Delhi)
            visa_type (str): Visa type to monitor (default: H1B)
            check_interval (int): Check interval in seconds (default: 120 = 2 minutes)
        """
        self.url = "https://checkvisaslots.com/latest-us-visa-availability.html"
        self.city = city
        self.visa_type = visa_type.upper()
        self.check_interval = check_interval
        self.previous_status = None
        self.driver = None

    def setup_driver(self):
        """Setup Chrome WebDriver with appropriate options"""
        try:
            chrome_options = Options()

            # Run in headless mode (no GUI)
            chrome_options.add_argument('--headless')

            # Additional options to avoid detection
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

            # Disable images and CSS for faster loading (optional)
            # prefs = {'profile.managed_default_content_settings.images': 2}
            # chrome_options.add_experimental_option('prefs', prefs)

            # Hide automation flags
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)

            # Initialize driver
            self.driver = webdriver.Chrome(options=chrome_options)

            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            logging.info("Chrome WebDriver initialized successfully")
            return True

        except WebDriverException as e:
            logging.error(f"Failed to initialize WebDriver: {e}")
            logging.error("Make sure Chrome and ChromeDriver are installed")
            logging.error("Install ChromeDriver: https://chromedriver.chromium.org/downloads")
            return False

    def close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            logging.info("WebDriver closed")

    def fetch_page(self):
        """Fetch the visa availability page using Selenium"""
        try:
            if not self.driver:
                if not self.setup_driver():
                    return None

            logging.info(f"Loading page: {self.url}")
            self.driver.get(self.url)

            # Wait for page to load (adjust timeout as needed)
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Additional wait for dynamic content
            time.sleep(3)

            # Get page source
            html_content = self.driver.page_source
            logging.info("Page loaded successfully")
            return html_content

        except TimeoutException:
            logging.error("Timeout while loading page")
            return None
        except WebDriverException as e:
            logging.error(f"WebDriver error: {e}")
            # Try to reinitialize driver
            self.close_driver()
            return None
        except Exception as e:
            logging.error(f"Error fetching page: {e}")
            return None

    def parse_visa_data(self, html_content=None):
        """
        Parse page content to find visa availability information

        Args:
            html_content (str): HTML content (optional, will use driver if not provided)

        Returns:
            dict: Visa availability information
        """
        try:
            results = {
                'found': False,
                'availability': None,
                'date': None,
                'details': [],
                'raw_text': ''
            }

            # Get page text
            if self.driver:
                page_text = self.driver.find_element(By.TAG_NAME, "body").text.lower()
                results['raw_text'] = page_text

                # Search for tables containing visa data
                tables = self.driver.find_elements(By.TAG_NAME, "table")

                for table in tables:
                    try:
                        table_text = table.text.lower()
                        if self.city.lower() in table_text and self.visa_type.lower() in table_text:
                            rows = table.find_elements(By.TAG_NAME, "tr")
                            for row in rows:
                                row_text = row.text.lower()
                                if self.city.lower() in row_text:
                                    results['found'] = True
                                    results['details'].append(row.text)
                    except Exception as e:
                        logging.debug(f"Error parsing table: {e}")
                        continue

                # Search for specific elements with visa information
                # Look for divs, spans, or other elements
                city_elements = self.driver.find_elements(By.XPATH, f"//*[contains(translate(text(), 'DELHI', 'delhi'), '{self.city.lower()}')]")

                for element in city_elements:
                    try:
                        # Check if visa type is nearby
                        parent = element.find_element(By.XPATH, "./..")
                        parent_text = parent.text.lower()

                        if self.visa_type.lower() in parent_text:
                            results['found'] = True
                            results['details'].append(parent.text)
                    except Exception as e:
                        logging.debug(f"Error parsing element: {e}")
                        continue

                # Check for availability keywords
                if self.city.lower() in page_text and self.visa_type.lower() in page_text:
                    if any(keyword in page_text for keyword in ['available', 'open', 'slot']):
                        results['found'] = True
                        if not results['details']:
                            results['availability'] = "Potential availability detected - check the website"

            return results

        except Exception as e:
            logging.error(f"Error parsing visa data: {e}")
            return None

    def play_alert_sound(self):
        """Play an alert sound based on the operating system"""
        system = platform.system()
        try:
            if system == "Darwin":  # macOS
                subprocess.run(['afplay', '/System/Library/Sounds/Glass.aiff'])
            elif system == "Linux":
                # Try different methods for Linux
                try:
                    subprocess.run(['paplay', '/usr/share/sounds/freedesktop/stereo/bell.oga'],
                                 stderr=subprocess.DEVNULL, check=False)
                except FileNotFoundError:
                    try:
                        subprocess.run(['beep'], stderr=subprocess.DEVNULL, check=False)
                    except FileNotFoundError:
                        print('\a')  # Terminal bell
            elif system == "Windows":
                import winsound
                winsound.Beep(1000, 1000)  # Frequency 1000Hz, Duration 1000ms
        except Exception as e:
            logging.warning(f"Could not play sound: {e}")
            print('\a' * 3)  # Terminal bell as fallback

    def send_desktop_notification(self, title, message):
        """Send a desktop notification"""
        system = platform.system()
        try:
            if system == "Darwin":  # macOS
                script = f'display notification "{message}" with title "{title}"'
                subprocess.run(['osascript', '-e', script])
            elif system == "Linux":
                subprocess.run(['notify-send', title, message])
            elif system == "Windows":
                # Windows toast notification
                try:
                    from win10toast import ToastNotifier
                    toaster = ToastNotifier()
                    toaster.show_toast(title, message, duration=10)
                except ImportError:
                    logging.warning("win10toast not installed. Install with: pip install win10toast")
        except Exception as e:
            logging.warning(f"Could not send desktop notification: {e}")

    def send_alert(self, message):
        """Send an alert through multiple channels"""
        alert_title = f"🚨 {self.visa_type} VISA SLOT ALERT - {self.city.upper()}"

        # Console alert with visual emphasis
        print("\n" + "="*70)
        print(alert_title)
        print("="*70)
        print(message)
        print("="*70 + "\n")

        # Log the alert
        logging.warning(f"ALERT: {message}")

        # Desktop notification
        self.send_desktop_notification(alert_title, message)

        # Sound alert (play multiple times for emphasis)
        for _ in range(3):
            self.play_alert_sound()
            time.sleep(0.5)

    def check_slots(self):
        """Check for available visa slots"""
        logging.info(f"Checking {self.visa_type} visa slots for {self.city}...")

        html_content = self.fetch_page()
        if not html_content:
            logging.warning("Could not fetch page content. Will retry in next cycle.")
            return

        visa_data = self.parse_visa_data(html_content)

        if not visa_data:
            logging.warning("Could not parse visa data. Will retry in next cycle.")
            return

        current_status = str(visa_data)

        # Check if status has changed
        if visa_data.get('found'):
            alert_message = f"✅ Visa information found for {self.city}!\n"
            alert_message += f"🔍 Check URL: {self.url}\n\n"

            if visa_data.get('details'):
                alert_message += "📋 Details:\n"
                for detail in visa_data['details'][:5]:  # Limit to first 5 entries
                    alert_message += f"  • {detail}\n"

            if visa_data.get('availability'):
                alert_message += f"\n📅 {visa_data['availability']}"

            # Send alert if this is new information or status changed
            if current_status != self.previous_status:
                self.send_alert(alert_message)
                self.previous_status = current_status
            else:
                logging.info(f"✓ Slots still available for {self.city}")
        else:
            if self.previous_status is not None and self.previous_status != current_status:
                logging.info(f"Status changed - No specific information found for {self.city} {self.visa_type}")
            else:
                logging.info(f"ℹ No slots information found for {self.city} {self.visa_type}")

            self.previous_status = current_status

    def run(self):
        """Main monitoring loop"""
        print(f"\n{'='*70}")
        print(f"US Visa Slot Monitor Started (Selenium Version)")
        print(f"{'='*70}")
        print(f"Monitoring: {self.visa_type} visa slots in {self.city.upper()}")
        print(f"Check interval: {self.check_interval} seconds ({self.check_interval//60} minutes)")
        print(f"URL: {self.url}")
        print(f"{'='*70}\n")

        iteration = 0
        try:
            while True:
                try:
                    iteration += 1
                    print(f"\n[Check #{iteration}] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

                    self.check_slots()

                    logging.info(f"⏳ Waiting {self.check_interval} seconds until next check...")
                    time.sleep(self.check_interval)

                except KeyboardInterrupt:
                    raise  # Re-raise to handle in outer try-except
                except Exception as e:
                    logging.error(f"❌ Unexpected error: {e}")
                    logging.info(f"Waiting {self.check_interval} seconds before retry...")
                    time.sleep(self.check_interval)

        except KeyboardInterrupt:
            print("\n\n🛑 Monitoring stopped by user.")
            logging.info("Monitoring stopped by user")
        finally:
            self.close_driver()


def main():
    """Main function"""
    # Configuration
    CITY = "Delhi"
    VISA_TYPE = "H1B"
    CHECK_INTERVAL = 120  # 2 minutes in seconds

    # Create and run monitor
    monitor = VisaSlotMonitorSelenium(
        city=CITY,
        visa_type=VISA_TYPE,
        check_interval=CHECK_INTERVAL
    )

    monitor.run()


if __name__ == "__main__":
    main()
