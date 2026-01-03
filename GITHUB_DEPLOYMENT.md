# GitHub Actions Deployment Guide

## ✅ What You Get
- **100% Free Forever** - No credit card, no server costs
- **Automatic Monitoring** - Runs every 20 minutes during market hours
- **Email Alerts** - Get notified of significant insider purchases
- **Zero Maintenance** - GitHub handles everything

---

## 🚀 Setup Steps

### Step 1: Create GitHub Repository

1. Go to https://github.com and sign in (or create free account)
2. Click the **+** in top right → **New repository**
3. Name it: `insider-trading-monitor`
4. Set to **Private** (recommended to keep your email secrets safe)
5. Click **Create repository**

---

### Step 2: Upload Your Code

**Option A: Using GitHub Web Interface (Easiest)**

1. In your new repo, click **Add file** → **Upload files**
2. Upload these files/folders:
   - `customized_tools/insider_monitor_github.py`
   - `customized_tools/email_config.example.py`
   - `.github/workflows/insider_check.yml`
   - `edgartools/` folder (entire folder with all files)
3. Click **Commit changes**

**Option B: Using Git Command Line**

```bash
cd "c:\Users\nguye\insider trading"
git init
git add customized_tools/insider_monitor_github.py
git add customized_tools/email_config.example.py
git add .github/workflows/insider_check.yml
git add edgartools/
git commit -m "Initial commit - Insider Trading Monitor"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/insider-trading-monitor.git
git push -u origin main
```

---

### Step 3: Configure Email Secrets

**CRITICAL:** Never put passwords in code! Use GitHub Secrets.

1. Go to your GitHub repo page
2. Click **Settings** (top bar)
3. On left sidebar: **Secrets and variables** → **Actions**
4. Click **New repository secret**

Add these 3 secrets:

| Secret Name | Value |
|-------------|-------|
| `EMAIL_USER` | `ndtungg006@gmail.com` |
| `EMAIL_PASS` | Your 16-character Gmail App Password |
| `EMAIL_RECIPIENT` | `ndtungg006@gmail.com` (or different email) |

**How to get Gmail App Password:**
1. Go to https://myaccount.google.com/security
2. Enable **2-Step Verification** (required)
3. Go back to Security → **2-Step Verification**
4. Scroll down to **App passwords**
5. Generate password for "Mail" / "Other device"
6. Copy the 16-character password (no spaces)
7. Use this as `EMAIL_PASS` secret

---

### Step 4: Enable GitHub Actions

1. In your repo, click the **Actions** tab
2. If prompted, click **I understand my workflows, go ahead and enable them**
3. You should see "Insider Trading Monitor" workflow

---

### Step 5: Test It Now!

Don't wait 20 minutes - test immediately:

1. Go to **Actions** tab
2. Click **Insider Trading Monitor** workflow
3. Click **Run workflow** (right side)
4. Click green **Run workflow** button

Watch the logs - it should:
- ✅ Install dependencies
- ✅ Check Form 4 filings
- ✅ Send email if matches found
- ✅ Show "Check complete!"

---

## 📊 What Happens Next

- Runs **every 20 minutes** during market hours (9 AM - 5 PM ET, Monday-Friday)
- Checks **latest 100 Form 4 filings**
- Filters by your criteria:
  - High-value titles (CEO, CFO, President, Director, etc.)
  - Market cap > $1B
  - Purchase value > $500K
  - Transaction code = 'P' (Open Market Purchase)
- Sends **HTML email** when matches found

---

## 🔍 Monitoring the Bot

### View Run History
- Go to **Actions** tab
- See all past runs, logs, and results

### Check if it's Working
- You'll see green checkmarks ✅ for successful runs
- Red X ❌ means error (click to see logs)
- **Manual test:** Click "Run workflow" to trigger immediately

### Getting Logs
Each run shows:
```
📋 Fetching latest Form 4 filings...
  Found 1655 total filings
  🔍 Processing latest 100...

  🚨 MATCH #1!
     GOOGL - Sundar Pichai (CEO)
     Value: $2,500,000.00
     Market Cap: $1.8T

✅ Check complete! Processed 100 filings, found 1 matches
```

---

## ⚙️ Customization

### Change Check Frequency

Edit `.github/workflows/insider_check.yml`:

```yaml
# Every 20 minutes
- cron: '*/20 13-21 * * 1-5'

# Every 10 minutes (more frequent)
- cron: '*/10 13-21 * * 1-5'

# Every hour
- cron: '0 13-21 * * 1-5'
```

### Change Thresholds

Edit `insider_monitor_github.py`:

```python
MIN_TRANSACTION_VALUE = 500_000  # Change to 250_000 for lower threshold
MIN_MARKET_CAP = 1_000_000_000   # Change to 500_000_000 for smaller caps
```

Commit and push changes - GitHub will use the new settings.

---

## 🆘 Troubleshooting

### "Email not sent" error
- Check secrets are set correctly (no typos)
- Verify Gmail App Password is correct
- Enable 2FA on Gmail first

### Workflow not running automatically
- Check **Actions** tab is enabled
- Verify `.github/workflows/insider_check.yml` is in correct location
- GitHub Actions has 5-10 minute delay sometimes

### No emails received
- Check spam folder
- Manually run workflow and check logs
- Verify `EMAIL_RECIPIENT` secret is correct

### Python errors
- Check all files uploaded correctly
- Ensure `edgartools/` folder is included
- View full error in Actions logs

---

## 💰 Cost Breakdown

| Item | Cost |
|------|------|
| GitHub account | $0 |
| GitHub Actions (2,000 min/month free) | $0 |
| Storage | $0 |
| Email sending | $0 |
| **Total** | **$0.00 forever** |

---

## 🎯 Next Steps

1. ✅ Test the workflow manually
2. ✅ Verify email received
3. ✅ Let it run for 24 hours
4. ✅ Check Actions tab for results
5. ✅ Adjust thresholds if needed

**You're done!** The bot runs automatically, no terminal needed, no server maintenance, completely free forever.
