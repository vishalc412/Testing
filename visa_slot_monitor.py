#!/usr/bin/env python3
"""
US Visa Slot Monitor - Delhi H1B Appointments
Monitors https://checkvisaslots.com for H1B visa slot availability in Delhi
"""

import time
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import logging
import sys
import platform
import subprocess

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('visa_monitor.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

class VisaSlotMonitor:
    def __init__(self, city="Delhi", visa_type="H1B", check_interval=120):
        """
        Initialize the visa slot monitor

        Args:
            city (str): City to monitor (default: Delhi)
            visa_type (str): Visa type to monitor (default: H1B)
            check_interval (int): Check interval in seconds (default: 120 = 2 minutes)
        """
        self.url = "https://checkvisaslots.com/latest-us-visa-availability.html"
        self.city = city.lower()
        self.visa_type = visa_type.upper()
        self.check_interval = check_interval
        self.previous_status = None

        # Headers to mimic a real browser
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        }

    def fetch_page(self):
        """Fetch the visa availability page"""
        try:
            session = requests.Session()
            response = session.get(self.url, headers=self.headers, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            logging.error(f"Error fetching page: {e}")
            return None

    def parse_visa_data(self, html_content):
        """
        Parse HTML content to find visa availability information

        Args:
            html_content (str): HTML content of the page

        Returns:
            dict: Visa availability information
        """
        if not html_content:
            return None

        try:
            soup = BeautifulSoup(html_content, 'html.parser')

            # Look for tables, divs, or other elements containing visa data
            # This is a general approach - may need adjustment based on actual page structure
            results = {
                'found': False,
                'availability': None,
                'date': None,
                'details': []
            }

            # Search for text containing both city and visa type
            page_text = soup.get_text().lower()

            # Look for tables
            tables = soup.find_all('table')
            for table in tables:
                table_text = table.get_text().lower()
                if self.city in table_text and self.visa_type.lower() in table_text:
                    rows = table.find_all('tr')
                    for row in rows:
                        row_text = row.get_text().lower()
                        if self.city in row_text:
                            cells = row.find_all(['td', 'th'])
                            cell_texts = [cell.get_text(strip=True) for cell in cells]
                            results['found'] = True
                            results['details'].append(' | '.join(cell_texts))

            # Also search in divs and other containers
            containers = soup.find_all(['div', 'section', 'article'])
            for container in containers:
                text = container.get_text().lower()
                if self.city in text and self.visa_type.lower() in text:
                    # Check for availability indicators
                    if any(keyword in text for keyword in ['available', 'open', 'slots']):
                        results['found'] = True
                        results['availability'] = container.get_text(strip=True)

            return results

        except Exception as e:
            logging.error(f"Error parsing HTML: {e}")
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

        # Sound alert
        self.play_alert_sound()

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
            alert_message = f"Visa information found for {self.city}!\n"
            if visa_data.get('details'):
                alert_message += "\nDetails:\n" + "\n".join(visa_data['details'])
            if visa_data.get('availability'):
                alert_message += f"\n\nAvailability: {visa_data['availability']}"

            # Send alert if this is new information or status changed
            if current_status != self.previous_status:
                self.send_alert(alert_message)
                self.previous_status = current_status
            else:
                logging.info(f"Slots still available for {self.city}")
        else:
            if self.previous_status is not None and self.previous_status != current_status:
                logging.info(f"Status changed - No specific information found for {self.city} {self.visa_type}")
            else:
                logging.info(f"No specific slots information found for {self.city} {self.visa_type}")

            self.previous_status = current_status

    def run(self):
        """Main monitoring loop"""
        print(f"\n{'='*70}")
        print(f"US Visa Slot Monitor Started")
        print(f"{'='*70}")
        print(f"Monitoring: {self.visa_type} visa slots in {self.city.upper()}")
        print(f"Check interval: {self.check_interval} seconds ({self.check_interval//60} minutes)")
        print(f"URL: {self.url}")
        print(f"{'='*70}\n")

        iteration = 0
        while True:
            try:
                iteration += 1
                print(f"\n[Check #{iteration}] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

                self.check_slots()

                logging.info(f"Waiting {self.check_interval} seconds until next check...")
                time.sleep(self.check_interval)

            except KeyboardInterrupt:
                print("\n\nMonitoring stopped by user.")
                logging.info("Monitoring stopped by user")
                break
            except Exception as e:
                logging.error(f"Unexpected error: {e}")
                logging.info(f"Waiting {self.check_interval} seconds before retry...")
                time.sleep(self.check_interval)


def main():
    """Main function"""
    # Configuration
    CITY = "Delhi"
    VISA_TYPE = "H1B"
    CHECK_INTERVAL = 120  # 2 minutes in seconds

    # Create and run monitor
    monitor = VisaSlotMonitor(
        city=CITY,
        visa_type=VISA_TYPE,
        check_interval=CHECK_INTERVAL
    )

    monitor.run()


if __name__ == "__main__":
    main()
