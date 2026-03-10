# Significant Insider Trading Monitor

A Python script that monitors SEC Form 4 filings for significant insider purchases by high-level executives at large-cap companies.

## Features

- **Real-time monitoring** of SEC Form 4 filings
- **Executive-focused** - Only tracks CEO, CFO, Directors, and other C-suite purchases
- **High-value filtering** - Only alerts on purchases > $500,000
- **Large-cap only** - Filters companies with Market Cap > $2 Billion
- **Email alerts** - Instant notifications with detailed transaction info
- **Robust error handling** - Continues running even if API calls fail

## Installation

1. **Install dependencies:**
```bash
pip install edgartools yfinance
```

2. **Configure email settings:**

Open `significant_insider_monitor.py` and update the `EMAIL_CONFIG` section:

```python
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',  # Your SMTP server
    'smtp_port': 587,
    'sender_email': 'your_email@gmail.com',  # Your email
    'sender_password': 'your_app_password',   # Your app password
    'recipient_email': 'your_email@gmail.com'
}
```

### Gmail Setup
1. Enable 2-Factor Authentication on your Google account
2. Generate an App Password:
   - Go to https://myaccount.google.com/security
   - Look for the "Search Google Account" bar at the very top of the screen (magnifying glass icon).
   - Type "App passwords" into that bar.
   - Copy the 16-character password
3. Use this app password in the `sender_password` field

## Usage

### Run the monitor:

```bash
cd "c:\Users\nguye\insider trading\customized_tools"
python significant_insider_monitor.py
```

### The script will:
1. Check for new Form 4 filings every 60 seconds
2. Filter for transactions that meet ALL criteria:
   - Transaction code 'P' (Open Market Purchase)
   - Transaction value > $500,000
   - Insider is CEO, CFO, Director, or similar high-level executive
   - Company market cap > $2 Billion
3. Send email alert when a match is found
4. Continue monitoring indefinitely

## Monitoring Criteria

### High-Value Titles Tracked:
- CEO, CFO, COO, CTO
- President, Chairman, Vice Chairman
- Directors
- Chief Executive/Financial/Operating/Technology Officers

### Thresholds:
- **Minimum Transaction Value**: $500,000
- **Minimum Market Cap**: $2 Billion
- **Transaction Type**: Open Market Purchase (Code 'P') only

### What's Filtered Out:
- Small-cap and penny stocks (< $2B market cap)
- Non-purchase transactions (sales, grants, awards, etc.)
- Low-value purchases (< $500K)
- Non-executive insider trades

## Customization

### Change check frequency:
```python
CHECK_INTERVAL = 120  # Check every 2 minutes instead of 1
```

### Adjust thresholds:
```python
MIN_TRANSACTION_VALUE = 1_000_000  # Require $1M+ purchases
MIN_MARKET_CAP = 10_000_000_000    # Require $10B+ market cap
```

### Add more titles:
```python
HIGH_VALUE_TITLES = [
    'CEO', 'CFO', 'COO', 'CTO', 
    'President', 'Chairman', 'Director',
    'VP', 'Senior Vice President'
]
```

### Change recipient email:
```python
EMAIL_CONFIG = {
    # ...
    'recipient_email': 'your_email@example.com'  # Change this
}
```

## Understanding Transaction Codes

The script only monitors code 'P', but here are all SEC transaction codes:

- **P**: Open market or private purchase ✅ (Monitored)
- **S**: Open market or private sale
- **A**: Grant, award, or other acquisition
- **D**: Disposition to the issuer
- **F**: Payment of exercise price or tax liability
- **M**: Exercise or conversion of derivative
- **G**: Gift
