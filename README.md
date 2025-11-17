# US Visa Slot Alert Monitor

A simple tool to monitor H1B visa appointment slots in Delhi. Checks the website every 2 minutes and alerts you when slots are found.

## Requirements

1. **Google Chrome** - Download from https://www.google.com/chrome/
2. **ChromeDriver** - Must match your Chrome version
   - Download from https://chromedriver.chromium.org/downloads
   - Add to your system PATH
3. **Python 3.7+**

## Installation

```bash
# Install Python dependency
pip install selenium

# Or use requirements file
pip install -r requirements.txt
```

## Usage

```bash
python3 visa_alert.py
```

The program will:
- Check the website every 2 minutes
- Print status of each check
- Sound an alert and show details when slots are found
- Keep running until you press Ctrl+C

## Configuration

Edit these values in `visa_alert.py`:

```python
CITY = "Delhi"                    # Change city here
VISA_TYPE = "H1B"                 # Change visa type here
CHECK_INTERVAL_MINUTES = 2        # Change interval here
```

## Troubleshooting

**"Could not start Chrome browser"**
- Make sure Google Chrome is installed
- Install ChromeDriver matching your Chrome version
- Verify ChromeDriver is in your PATH: `chromedriver --version`

**No slots found**
- The website may not have data for your city/visa type
- Website structure may have changed
- Check the URL manually: https://checkvisaslots.com/latest-us-visa-availability.html

## Running in Background

**Linux/Mac:**
```bash
nohup python3 visa_alert.py > output.log 2>&1 &
```

**To stop:**
```bash
pkill -f visa_alert.py
```

## Notes

- Use reasonable check intervals (2+ minutes) to avoid overloading the website
- The website may implement rate limiting or CAPTCHA
- Always verify slot availability on the official US visa appointment website
