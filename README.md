# US Visa Slot Monitor - Delhi H1B Appointments

A Python-based monitoring tool that automatically checks for H1B visa appointment availability in Delhi on https://checkvisaslots.com and sends alerts when slots are found.

## Features

✅ **Automatic Monitoring**: Checks visa availability every 2 minutes (configurable)
✅ **Multi-Channel Alerts**: Desktop notifications, sound alerts, and console messages
✅ **Two Implementations**: Basic HTTP requests and Selenium-based browser automation
✅ **Detailed Logging**: All activities logged to file for review
✅ **Cross-Platform**: Works on Windows, macOS, and Linux
✅ **Customizable**: Easy to modify city, visa type, and check interval

## Installation

### Prerequisites

1. **Python 3.7 or higher**
   ```bash
   python3 --version
   ```

2. **Google Chrome** (for Selenium version)
   - Download from: https://www.google.com/chrome/

3. **ChromeDriver** (for Selenium version)
   - Download from: https://chromedriver.chromium.org/downloads
   - Make sure ChromeDriver version matches your Chrome version
   - Add ChromeDriver to your system PATH

### Install Python Dependencies

```bash
# Clone or download the repository
cd /path/to/visa-slot-monitor

# Install required packages
pip install -r requirements.txt
```

## Usage

### Option 1: Basic Version (Recommended to try first)

```bash
python3 visa_slot_monitor.py
```

This version uses HTTP requests with proper headers to fetch the page. It's faster and uses less resources.

### Option 2: Selenium Version (More Reliable)

```bash
python3 visa_slot_monitor_selenium.py
```

This version uses a real browser (Chrome) to load the page, which helps bypass anti-scraping measures. Use this if the basic version doesn't work.

## Configuration

Edit the configuration section in either script to customize:

```python
# At the bottom of the script in main() function
CITY = "Delhi"              # Change to your preferred city
VISA_TYPE = "H1B"          # Change to your visa type (H1B, F1, B1, etc.)
CHECK_INTERVAL = 120       # Time between checks in seconds (120 = 2 minutes)
```

### Example Configurations

**For F1 visa in Mumbai:**
```python
CITY = "Mumbai"
VISA_TYPE = "F1"
CHECK_INTERVAL = 120
```

**Check every 5 minutes:**
```python
CHECK_INTERVAL = 300  # 5 minutes = 300 seconds
```

**Check every 30 seconds (not recommended - may get blocked):**
```python
CHECK_INTERVAL = 30
```

## How It Works

1. **Fetches the webpage** from checkvisaslots.com
2. **Parses the HTML** to find visa availability information
3. **Searches for your city and visa type** in the page content
4. **Sends alerts** when relevant information is found:
   - 🔊 Plays a sound alert
   - 📬 Shows a desktop notification
   - 📝 Logs details to console and file
5. **Waits** for the specified interval
6. **Repeats** the process continuously

## Alert System

When a slot is found, you'll receive:

1. **Console Alert**: Large, visible message in the terminal
2. **Sound Alert**: Beep or system sound (3 times for Selenium version)
3. **Desktop Notification**: Native OS notification
4. **Log File**: Detailed information saved to `visa_monitor.log` or `visa_monitor_selenium.log`

## Output Files

- `visa_monitor.log`: Log file for basic version
- `visa_monitor_selenium.log`: Log file for Selenium version

## Troubleshooting

### Issue: "403 Forbidden" or page won't load

**Solution**: Use the Selenium version instead:
```bash
python3 visa_slot_monitor_selenium.py
```

### Issue: ChromeDriver errors

**Solutions**:
1. Ensure Chrome and ChromeDriver versions match
2. Download correct ChromeDriver from https://chromedriver.chromium.org/downloads
3. Add ChromeDriver to system PATH:
   - **Linux/Mac**: `export PATH=$PATH:/path/to/chromedriver`
   - **Windows**: Add ChromeDriver directory to Environment Variables

### Issue: No desktop notifications

**Solutions**:
- **Linux**: Install `libnotify-bin`
  ```bash
  sudo apt-get install libnotify-bin
  ```
- **Windows**: Install win10toast
  ```bash
  pip install win10toast
  ```
- **macOS**: Notifications should work by default

### Issue: No sound alerts

**Solutions**:
- **Linux**: Install PulseAudio
  ```bash
  sudo apt-get install pulseaudio pulseaudio-utils
  ```
- Sound may not work in headless environments (servers without audio)

### Issue: Program keeps running but no results

**Solution**: The website structure may have changed. Check the log files for errors and consider:
1. Manually visiting the website to verify it's accessible
2. Adjusting the parsing logic in the `parse_visa_data()` method
3. Checking if the website has implemented CAPTCHA or other protections

## Running in Background

### Linux/Mac (using nohup)
```bash
nohup python3 visa_slot_monitor_selenium.py &
```

View logs in real-time:
```bash
tail -f visa_monitor_selenium.log
```

### Using screen (Linux/Mac)
```bash
screen -S visa-monitor
python3 visa_slot_monitor_selenium.py
# Press Ctrl+A then D to detach
# Reattach with: screen -r visa-monitor
```

### Windows (using pythonw)
```cmd
pythonw visa_slot_monitor_selenium.py
```

## Advanced Customization

### Adding Email Alerts

Add this method to the monitor class:

```python
import smtplib
from email.mime.text import MIMEText

def send_email_alert(self, message):
    """Send email alert"""
    sender = "your-email@gmail.com"
    recipient = "recipient@gmail.com"
    password = "your-app-password"  # Use app-specific password

    msg = MIMEText(message)
    msg['Subject'] = f"Visa Slot Alert - {self.city}"
    msg['From'] = sender
    msg['To'] = recipient

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender, password)
            server.send_message(msg)
        logging.info("Email alert sent")
    except Exception as e:
        logging.error(f"Failed to send email: {e}")
```

Then call `self.send_email_alert(alert_message)` in the `send_alert()` method.

### Monitoring Multiple Cities

Create separate instances or modify the script to loop through multiple cities:

```python
cities = ["Delhi", "Mumbai", "Chennai", "Kolkata", "Hyderabad"]
for city in cities:
    monitor = VisaSlotMonitor(city=city, visa_type="H1B", check_interval=120)
    # Check each city...
```

## Important Notes

⚠️ **Responsible Usage**:
- Don't set check intervals too low (< 60 seconds) as this may be considered aggressive scraping
- The website may implement rate limiting or blocking
- Always respect the website's terms of service

⚠️ **Reliability**:
- This tool depends on the structure of the website remaining consistent
- Website changes may require script updates
- No guarantee of 100% accuracy - always verify on the official website

⚠️ **Legal Disclaimer**:
- This tool is for educational and personal use only
- Web scraping may violate some websites' terms of service
- Use at your own risk

## Support

For issues or questions:
1. Check the log files for detailed error messages
2. Ensure all dependencies are installed correctly
3. Verify ChromeDriver version matches Chrome version (for Selenium version)
4. Try both versions to see which works better

## License

This project is provided as-is for educational and personal use.

## Contributing

Feel free to:
- Report bugs
- Suggest improvements
- Submit pull requests
- Share your customizations

---

**Good luck with your visa appointment! 🎉**
