#!/usr/bin/env python3
"""
US Visa Slot Alert Monitor

Monitors checkvisaslots.com for H1B visa appointments in Delhi.
Checks every 2 minutes and alerts when slots are found.

Requirements:
- Google Chrome browser (for web scraping)
- ChromeDriver (matching Chrome version)
- Python packages: selenium

Installation:
1. Install Chrome: https://www.google.com/chrome/
2. pip install selenium
3. Run: python3 visa_alert.py
"""

import time
import sys
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.common.exceptions import WebDriverException


class VisaMonitor:
    """Monitor visa slots and send alerts when found."""

    def __init__(self, city="Delhi", visa_type="H1B", interval_minutes=2):
        """
        Initialize monitor.

        Args:
            city: City to monitor (default: Delhi)
            visa_type: Visa type to monitor (default: H1B)
            interval_minutes: Minutes between checks (default: 2)
        """
        self.url = "https://checkvisaslots.com/latest-us-visa-availability.html"
        self.city = city
        self.visa_type = visa_type
        self.interval = interval_minutes * 60
        self.driver = None
        self.last_status = None

    def setup_browser(self):
        """Setup Chrome browser for scraping."""
        options = Options()
        options.add_argument('--headless')  # Run without GUI
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')

        try:
            self.driver = webdriver.Chrome(options=options)
            return True
        except WebDriverException as e:
            print(f"ERROR: Could not start Chrome browser")
            print(f"Details: {e}")
            print("\nPlease ensure:")
            print("1. Google Chrome is installed")
            print("2. ChromeDriver is installed and in PATH")
            print("3. ChromeDriver version matches Chrome version")
            return False

    def check_slots(self):
        """
        Check website for visa slots.

        Returns:
            dict: Contains 'found' (bool) and 'details' (list of strings)
        """
        if not self.driver:
            if not self.setup_browser():
                return None

        try:
            # Load the page
            self.driver.get(self.url)
            time.sleep(3)  # Let page load

            # Get page text
            body = self.driver.find_element(By.TAG_NAME, "body")
            page_text = body.text.lower()

            result = {'found': False, 'details': []}

            # Check if city and visa type are mentioned
            if self.city.lower() not in page_text:
                return result

            if self.visa_type.lower() not in page_text:
                return result

            # Find tables with visa data
            tables = self.driver.find_elements(By.TAG_NAME, "table")

            for table in tables:
                table_text = table.text.lower()

                # Check if this table has our city and visa type
                if self.city.lower() in table_text and self.visa_type.lower() in table_text:
                    rows = table.find_elements(By.TAG_NAME, "tr")

                    for row in rows:
                        row_text = row.text

                        # If row contains our city, save it
                        if self.city.lower() in row_text.lower():
                            result['found'] = True
                            result['details'].append(row_text)

            return result

        except Exception as e:
            print(f"ERROR checking slots: {e}")
            return None

    def send_alert(self, details):
        """
        Display alert when slots are found.

        Args:
            details: List of strings with slot information
        """
        print("\n" + "="*70)
        print(f"🚨 ALERT: {self.visa_type} SLOTS FOUND IN {self.city.upper()}!")
        print("="*70)
        print(f"\nURL: {self.url}")
        print(f"\nDetails:")
        for detail in details:
            print(f"  {detail}")
        print("\n" + "="*70)

        # Terminal bell sound
        print('\a' * 3)

    def run(self):
        """Main monitoring loop."""
        print("="*70)
        print("US Visa Slot Monitor")
        print("="*70)
        print(f"Monitoring: {self.visa_type} in {self.city}")
        print(f"Check interval: {self.interval//60} minutes")
        print(f"URL: {self.url}")
        print("="*70)
        print("\nPress Ctrl+C to stop\n")

        check_count = 0

        try:
            while True:
                check_count += 1
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                print(f"[{timestamp}] Check #{check_count}...", end=" ", flush=True)

                result = self.check_slots()

                if result is None:
                    print("FAILED")
                    print("Retrying in next cycle...")
                elif result['found']:
                    print("SLOTS FOUND!")

                    # Only alert if status changed
                    current = str(result['details'])
                    if current != self.last_status:
                        self.send_alert(result['details'])
                        self.last_status = current
                    else:
                        print("(Same as before - no new alert)")
                else:
                    print("No slots")

                # Wait before next check
                time.sleep(self.interval)

        except KeyboardInterrupt:
            print("\n\nStopping monitor...")
        finally:
            if self.driver:
                self.driver.quit()
            print("Monitor stopped.")


def main():
    """Entry point."""
    # Configuration - edit these values
    CITY = "Delhi"
    VISA_TYPE = "H1B"
    CHECK_INTERVAL_MINUTES = 2

    monitor = VisaMonitor(
        city=CITY,
        visa_type=VISA_TYPE,
        interval_minutes=CHECK_INTERVAL_MINUTES
    )

    monitor.run()


if __name__ == "__main__":
    main()
