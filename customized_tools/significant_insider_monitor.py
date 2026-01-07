"""
Significant Insider Trading Monitor

This script monitors SEC Form 4 filings for significant insider purchases by high-level executives
at large-cap companies (Market Cap > $1B) and sends email alerts when purchases exceed $500,000.

Modes:
    - Local: Runs continuously, uses email_config.py (run with no args)
    - GitHub Actions: Single check and exit, uses environment variables (run with --once)

Requirements:
    pip install edgartools yfinance

Configuration:
    Local mode: Create email_config.py from email_config.example.py
    GitHub Actions: Set EMAIL_USER, EMAIL_PASS, EMAIL_RECIPIENT environment variables
"""

import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Set, List, Dict, Optional
import sys
import os
from zoneinfo import ZoneInfo

# Add edgartools to path if needed
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'edgartools'))

from edgar import set_identity, get_filings
import yfinance as yf

# Determine mode: GitHub Actions (env vars) or Local (email_config.py)
GITHUB_MODE = '--once' in sys.argv or os.environ.get('GITHUB_ACTIONS') == 'true'

if GITHUB_MODE:
    # GitHub Actions mode - use environment variables
    EMAIL_CONFIG = {
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'sender_email': os.environ.get('EMAIL_USER', ''),
        'sender_password': os.environ.get('EMAIL_PASS', ''),
        'recipient_email': os.environ.get('EMAIL_RECIPIENT', '')
    }
    if not all([EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'], EMAIL_CONFIG['recipient_email']]):
        print("❌ ERROR: Email environment variables not set!")
        print("   Required: EMAIL_USER, EMAIL_PASS, EMAIL_RECIPIENT")
        sys.exit(1)
else:
    # Local mode - use email_config.py
    try:
        from email_config import EMAIL_CONFIG
    except ImportError:
        print("❌ ERROR: email_config.py not found!")
        print("   Please copy email_config.example.py to email_config.py")
        print("   and update it with your email credentials.")
        print("   Or run with --once flag to use environment variables.")
        sys.exit(1)


# ============================================================================
# CONFIGURATION
# ============================================================================

# SEC Identity (Required by SEC EDGAR API)
set_identity("Insider Trading Monitor monitor@example.com")

# High-Value Executive Titles to Monitor
HIGH_VALUE_TITLES = [
    'CEO', 'CFO', 'COO', 'CTO', 'CRO', 'CPO', 'CCO', 'CAO', 'PAO', 'CMO',
    'President', 'Chairman', 'Chair',
    'Chief Executive Officer', 'Chief Financial Officer', 'Chief Investment Officer',
    'Chief Operating Officer', 'Chief Technology Officer', 'Chief Medical Officer',
    'Director', 'Vice Chairman', 'Executive Chairman', 'Chief Credit Officer',
    'Chief Revenue Officer', 'Chief Product Officer', 'Chief Commercial Officer',
    'Chief Accounting Officer', 'Principal Accounting Officer'
]

# Thresholds
MIN_TRANSACTION_VALUE = 500_000  # $500,000
MIN_MARKET_CAP = 1_000_000_000   # $1 Billion

# Monitoring Settings
CHECK_INTERVAL = 60  # seconds


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def is_valid_ticker(ticker: str) -> bool:
    """
    Check if a ticker symbol is valid.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        True if ticker appears valid
    """
    if not ticker or ticker.strip() == '':
        return False
    
    # Filter out common invalid patterns
    invalid_patterns = ['N/A', 'N A', 'NONE', 'UNKNOWN']
    ticker_upper = ticker.upper().strip()
    
    if ticker_upper in invalid_patterns:
        return False
    
    # Check for spaces (invalid ticker)
    if ' ' in ticker:
        return False
    
    return True


def get_market_cap(ticker: str) -> Optional[float]:
    """
    Fetch the market capitalization of a company using yfinance.
    
    Args:
        ticker: Stock ticker symbol
        
    Returns:
        Market cap in USD, or None if unavailable
    """
    # Validate ticker first
    if not is_valid_ticker(ticker):
        return None
    
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        market_cap = info.get('marketCap')
        return float(market_cap) if market_cap else None
    except Exception as e:
        # Only print error for valid-looking tickers
        if len(ticker) <= 6 and ticker.isalnum():
            print(f"  ⚠️  Error fetching market cap for {ticker}: {e}")
        return None


def is_high_value_title(title: str) -> bool:
    """
    Check if the insider's title matches any high-value position.
    
    Args:
        title: The insider's job title
        
    Returns:
        True if title matches a high-value position
    """
    if not title:
        return False
    
    # Normalize title: uppercase, collapse multiple spaces, strip
    title_normalized = ' '.join(title.upper().split())
    
    for hvt in HIGH_VALUE_TITLES:
        hvt_normalized = ' '.join(hvt.upper().split())
        if hvt_normalized in title_normalized:
            return True
    
    return False


def format_currency(amount: float) -> str:
    """Format a number as currency."""
    return f"${amount:,.2f}"


def format_large_number(num: float) -> str:
    """Format large numbers in billions or millions."""
    if num >= 1_000_000_000:
        return f"${num / 1_000_000_000:.2f}B"
    elif num >= 1_000_000:
        return f"${num / 1_000_000:.2f}M"
    else:
        return f"${num:,.0f}"


def send_email_alert(subject: str, body: str):
    """
    Send an email alert for significant insider trading.
    
    Args:
        subject: Email subject line
        body: Email body content
    """
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG['sender_email']
        msg['To'] = EMAIL_CONFIG['recipient_email']
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'html'))
        
        # Connect to SMTP server and send
        with smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port']) as server:
            server.starttls()
            server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
            server.send_message(msg)
        
        print(f"  ✅ Email sent successfully!")
        
    except Exception as e:
        print(f"  ❌ Error sending email: {e}")
        print(f"     Subject: {subject}")


def create_alert_email(
    ticker: str,
    company_name: str,
    insider_name: str,
    insider_title: str,
    transaction_value: float,
    shares: int,
    price_per_share: float,
    market_cap: float,
    filing_date: str,
    accession_number: str
) -> tuple[str, str]:
    """
    Create email subject and body for insider trading alert.
    
    Returns:
        Tuple of (subject, body)
    """
    subject = f"INSIDER TRADING ALERT: {ticker} - {insider_title} Bought {format_currency(transaction_value)}"
    
    body = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            .header {{ background-color: #1a73e8; color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .details {{ background-color: #f5f5f5; padding: 15px; margin: 10px 0; border-radius: 5px; }}
            .detail-row {{ margin: 8px 0; }}
            .label {{ font-weight: bold; color: #333; }}
            .value {{ color: #555; }}
            .highlight {{ color: #1a73e8; font-weight: bold; font-size: 1.2em; }}
            .footer {{ margin-top: 20px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 0.9em; color: #666; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Significant Insider Purchase Detected</h1>
        </div>
        
        <div class="content">
            <h2>Transaction Summary</h2>
            <div class="details">
                <div class="detail-row">
                    <span class="label">Company:</span> 
                    <span class="value">{company_name} ({ticker})</span>
                </div>
                <div class="detail-row">
                    <span class="label">Market Cap:</span> 
                    <span class="value highlight">{format_large_number(market_cap)}</span>
                </div>
                <div class="detail-row">
                    <span class="label">Insider:</span> 
                    <span class="value">{insider_name}</span>
                </div>
                <div class="detail-row">
                    <span class="label">Title:</span> 
                    <span class="value">{insider_title}</span>
                </div>
            </div>
            
            <h2>Purchase Details</h2>
            <div class="details">
                <div class="detail-row">
                    <span class="label">Total Purchase Value:</span> 
                    <span class="value highlight">{format_currency(transaction_value)}</span>
                </div>
                <div class="detail-row">
                    <span class="label">Shares Purchased:</span> 
                    <span class="value">{shares:,}</span>
                </div>
                <div class="detail-row">
                    <span class="label">Price per Share:</span> 
                    <span class="value">{format_currency(price_per_share)}</span>
                </div>
                <div class="detail-row">
                    <span class="label">Filing Date:</span> 
                    <span class="value">{filing_date}</span>
                </div>
            </div>
            
            <div class="footer">
                <p><strong>Why This Matters:</strong></p>
                <p>This alert was triggered because:</p>
                <ul>
                    <li>✓ High-level executive (CEO, CFO, Director, etc.)</li>
                    <li>✓ Large-cap company (Market Cap > $2B)</li>
                    <li>✓ Significant purchase (> $500K)</li>
                    <li>✓ Open market purchase (not grant/award)</li>
                </ul>
                <p>SEC Filing: {accession_number}</p>
                <p><em>Generated by Significant Insider Trading Monitor</em></p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return subject, body


# ============================================================================
# MAIN MONITORING LOGIC
# ============================================================================

def process_filing(filing, processed_filings: Set[str], iteration: int = 999, processed_count: int = 0) -> None:
    """
    Process a single Form 4 filing and send alert if criteria are met.
    
    Args:
        filing: Form 4 filing object
        processed_filings: Set of already processed accession numbers
        iteration: Current iteration number for debugging
        processed_count: Number of filings processed so far
    """
    accession_number = filing.accession_number
    
    # Skip if already processed
    if accession_number in processed_filings:
        return
    
    try:
        # Parse Form 4
        form4 = filing.obj()
        
        # Get basic information
        ticker = form4.issuer.ticker if hasattr(form4.issuer, 'ticker') else None
        company_name = form4.issuer.name if hasattr(form4.issuer, 'name') else "Unknown"
        
        if not ticker or not is_valid_ticker(ticker):
            if ticker and not is_valid_ticker(ticker):
                print(f"  ⚠️  Invalid ticker '{ticker}' for {company_name}, skipping...")
            processed_filings.add(accession_number)
            return
        
        # Get insider information
        reporting_owners = form4.reporting_owners if hasattr(form4, 'reporting_owners') else []
        if not reporting_owners or len(reporting_owners) == 0:
            processed_filings.add(accession_number)
            return
        
        # Get first reporting owner (usually only one)
        owner = reporting_owners[0]
        insider_name = owner.name if hasattr(owner, 'name') else "Unknown"
        
        # Get insider title - attributes are directly on owner object
        insider_title = ""
        title_parts = []
        
        # Get officer title if available (e.g., "CEO", "CFO", etc.)
        if hasattr(owner, 'officer_title') and owner.officer_title:
            title_parts.append(owner.officer_title)
        
        # Check for director
        if hasattr(owner, 'is_director') and owner.is_director:
            title_parts.append("Director")
        
        # Check for 10% owner
        if hasattr(owner, 'is_ten_pct_owner') and owner.is_ten_pct_owner:
            title_parts.append("10% Owner")
        
        # If still no title but is officer, use generic
        if not title_parts and hasattr(owner, 'is_officer') and owner.is_officer:
            title_parts.append("Officer")
        
        insider_title = ", ".join(title_parts) if title_parts else ""
        
        # Filter 3: Check if title is high-value
        if not is_high_value_title(insider_title):
            print(f"  ⏭️  {ticker} - {insider_name} ({insider_title}) - Not high-value title")
            processed_filings.add(accession_number)
            return
        
        # Filter 4: Check market cap
        market_cap = get_market_cap(ticker)
        if market_cap is None or market_cap < MIN_MARKET_CAP:
            print(f"  ⏭️  {ticker} - Market cap {format_large_number(market_cap) if market_cap else 'N/A'} < $1B threshold")
            processed_filings.add(accession_number)
            return
        
        # Get transactions
        non_derivative_table = form4.non_derivative_table if hasattr(form4, 'non_derivative_table') else None
        if not non_derivative_table or not hasattr(non_derivative_table, 'transactions'):
            processed_filings.add(accession_number)
            return
        
        transactions = non_derivative_table.transactions
        if not transactions or transactions.empty:
            processed_filings.add(accession_number)
            return
        
        # Filter transactions
        transaction_data = transactions.data if hasattr(transactions, 'data') else None
        if transaction_data is None or transaction_data.empty:
            processed_filings.add(accession_number)
            return
        
        # Filter 1: Only 'P' (Purchase) transactions
        purchases = transaction_data[transaction_data['Code'] == 'P']
        
        if purchases.empty:
            print(f"  ⏭️  {ticker} - {insider_name} - No open market purchases")
            processed_filings.add(accession_number)
            return
        
        # Calculate transaction values and filter by amount
        significant_purchases = []
        
        for _, transaction in purchases.iterrows():
            shares = transaction.get('Shares', 0)
            price = transaction.get('Price', 0)
            
            # Convert to numeric if needed
            try:
                shares = float(shares) if shares else 0
                price = float(price) if price else 0
            except (ValueError, TypeError):
                continue
            
            transaction_value = shares * price
            
            # Filter 2: Check if transaction value > $500K
            if transaction_value > MIN_TRANSACTION_VALUE:
                significant_purchases.append({
                    'shares': shares,
                    'price': price,
                    'value': transaction_value,
                    'date': transaction.get('Date', 'N/A')
                })
        
        # If we have significant purchases, send alert
        if significant_purchases:
            # Calculate totals
            total_shares = sum(p['shares'] for p in significant_purchases)
            total_value = sum(p['value'] for p in significant_purchases)
            avg_price = total_value / total_shares if total_shares > 0 else 0
            
            print(f"\n  🚨 SIGNIFICANT PURCHASE DETECTED!")
            print(f"     Company: {company_name} ({ticker})")
            print(f"     Market Cap: {format_large_number(market_cap)}")
            print(f"     Insider: {insider_name} ({insider_title})")
            print(f"     Purchase Value: {format_currency(total_value)}")
            print(f"     Shares: {total_shares:,.0f} @ {format_currency(avg_price)}")
            
            # Create and send email
            subject, body = create_alert_email(
                ticker=ticker,
                company_name=company_name,
                insider_name=insider_name,
                insider_title=insider_title,
                transaction_value=total_value,
                shares=int(total_shares),
                price_per_share=avg_price,
                market_cap=market_cap,
                filing_date=filing.filing_date if hasattr(filing, 'filing_date') else 'N/A',
                accession_number=accession_number
            )
            
            send_email_alert(subject, body)
        
        # Mark as processed
        processed_filings.add(accession_number)
        
    except Exception as e:
        print(f"  ❌ Error processing {accession_number}: {e}")
        import traceback
        traceback.print_exc()
        processed_filings.add(accession_number)


def monitor_insider_trading(run_once=False):
    """
    Main monitoring function.
    
    Args:
        run_once: If True, check once and exit (GitHub Actions mode)
                  If False, run continuously (local mode)
    """
    processed_filings: Set[str] = set()
    
    print(f"Monitoring Criteria:")
    print(f"  • Transaction Type: Open Market Purchase (Code 'P')")
    print(f"  • Minimum Value: {format_currency(MIN_TRANSACTION_VALUE)}")
    print(f"  • Minimum Market Cap: {format_large_number(MIN_MARKET_CAP)}")
    print(f"  • Executive Titles: {', '.join(HIGH_VALUE_TITLES[:5])}...")
    if not run_once:
        print(f"  • Check Interval: {CHECK_INTERVAL} seconds")
    print()
    
    iteration = 0
    
    while True:
        try:
            iteration += 1
            # Use Pacific Time for timestamps and date filtering
            pacific_tz = ZoneInfo("America/Los_Angeles")
            now_pt = datetime.now(pacific_tz)
            timestamp = now_pt.strftime("%Y-%m-%d %H:%M:%S PT")
            print(f"\n[{timestamp}] Iteration #{iteration} - Checking for new Form 4 filings...")
            
            # Fetch latest Form 4 filings
            filings = get_filings(form=4)
            
            # In GitHub Actions mode, filter to only today's filings
            if run_once:
                today = now_pt.strftime("%Y-%m-%d")
                original_count = len(filings) if filings else 0
                if filings:
                    # Convert filing_date to string if it's a datetime object
                    filtered_filings = []
                    for f in filings:
                        if hasattr(f, 'filing_date'):
                            # Handle both string and datetime types
                            filing_date_str = f.filing_date
                            if hasattr(filing_date_str, 'strftime'):
                                filing_date_str = filing_date_str.strftime("%Y-%m-%d")
                            elif isinstance(filing_date_str, str):
                                # Extract just the date part if it includes time
                                filing_date_str = filing_date_str.split('T')[0].split(' ')[0]
                            
                            if filing_date_str == today:
                                filtered_filings.append(f)
                    filings = filtered_filings
                print(f"  📅 Filtered to today's filings: {len(filings)} of {original_count}")
            
            if not filings or len(filings) == 0:
                print("    No Form 4 filings found")
            else:
                print(f"   Found {len(filings)} total Form 4 filings")
                
                # Process only the latest 100 to avoid processing too many
                max_to_process = 100
                processed_count = 0
                new_count = 0
                
                # Count new filings first
                for i, filing in enumerate(filings):
                    if i >= max_to_process:
                        break
                    if filing.accession_number not in processed_filings:
                        new_count += 1
                
                print(f"  🆕 Processing {new_count} new filings...")
                
                # Process each filing (limit to first 50)
                for i, filing in enumerate(filings):
                    if processed_count >= max_to_process:
                        break
                    process_filing(filing, processed_filings, iteration, processed_count)
                    processed_count += 1
            
            # Clean up processed filings set if it gets too large (keep last 1000)
            if len(processed_filings) > 1000:
                processed_filings = set(list(processed_filings)[-1000:])
            
            # Exit if running in single-check mode (GitHub Actions)
            if run_once:
                print(f"  ✓ Check complete. Exiting.")
                break
            
            print(f"  ✓ Iteration complete. Waiting {CHECK_INTERVAL} seconds...")
            time.sleep(CHECK_INTERVAL)
            
        except KeyboardInterrupt:
            print("\n\n🛑 Monitor stopped by user")
            break
            
        except Exception as e:
            print(f"\n  ❌ Error in main loop: {e}")
            import traceback
            traceback.print_exc()
            print(f"  ⏳ Continuing monitoring in {CHECK_INTERVAL} seconds...")
            time.sleep(CHECK_INTERVAL)
            # Don't break - continue monitoring


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    print("\n")
    print("╔════════════════════════════════════════════════════════════════╗")
    print("║     SIGNIFICANT INSIDER TRADING MONITOR                        ║")
    print("║     Monitoring high-value executive purchases at large caps    ║")
    print("╚════════════════════════════════════════════════════════════════╝")
    print("\n")
    
    # Validate email configuration (only for local mode)
    if not GITHUB_MODE and EMAIL_CONFIG.get('sender_email') == 'your_email@gmail.com':
        print("⚠️  WARNING: Email configuration not set!")
        print("   Please update email_config.py with your SMTP credentials.")
        print("   The script will continue but email alerts will fail.")
        print()
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(0)
    
    try:
        monitor_insider_trading(run_once=GITHUB_MODE)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
