# Mobile Data Email Setup Guide

## Problem: Emails Not Sending on Mobile Data

If emails are not being sent to `priyankamalakkunnath@gmail.com` when using mobile data, follow these steps:

## Step 1: Verify Email Configuration

1. **Check settings.py** - Ensure email settings are correct:
   ```python
   EMAIL_HOST_USER = 'priyankamalakkunnath@gmail.com'
   EMAIL_HOST_PASSWORD = 'your-app-password'  # No spaces!
   ```

2. **Test Email Connection**:
   ```bash
   python manage.py shell
   ```
   Then run:
   ```python
   from login.test_email import test_email
   test_email()
   ```

## Step 2: Configure Server URL for Mobile Data

When accessing from mobile data, the server URL in emails must be accessible from the internet.

### Option A: Use Your Public IP Address

1. Find your public IP:
   - Visit: https://whatismyipaddress.com/
   - Or run: `curl ifconfig.me`

2. Update `settings.py`:
   ```python
   EMAIL_BASE_URL = 'http://YOUR_PUBLIC_IP:8000'
   # Example: EMAIL_BASE_URL = 'http://123.45.67.89:8000'
   ```

3. **Important**: Make sure port 8000 is open in your firewall/router

### Option B: Use a Domain Name (Recommended for Production)

1. Get a domain name or use a service like ngrok
2. Update `settings.py`:
   ```python
   EMAIL_BASE_URL = 'https://yourdomain.com'
   ```

### Option C: Use ngrok for Testing (Easiest)

1. Install ngrok: https://ngrok.com/download
2. Start your Django server:
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```
3. In another terminal, start ngrok:
   ```bash
   ngrok http 8000
   ```
4. Copy the ngrok URL (e.g., `https://abc123.ngrok.io`)
5. Update `settings.py`:
   ```python
   EMAIL_BASE_URL = 'https://abc123.ngrok.io'
   ```

## Step 3: Firewall Configuration

### Windows Firewall:
1. Open Windows Defender Firewall
2. Click "Advanced settings"
3. Click "Inbound Rules" → "New Rule"
4. Select "Port" → Next
5. Select "TCP" and enter port "8000"
6. Allow the connection
7. Apply to all profiles

### Router Configuration (if accessing from outside local network):
1. Log into your router admin panel
2. Set up port forwarding:
   - External Port: 8000
   - Internal IP: Your computer's local IP
   - Internal Port: 8000
   - Protocol: TCP

## Step 4: Test Email Sending

1. **Run the test script**:
   ```bash
   python manage.py shell
   ```
   ```python
   exec(open('test_email.py').read())
   ```

2. **Check the console output** for any errors

3. **Check the email inbox** (and spam folder)

## Step 5: Debugging Email Issues

### Check Django Server Logs:
Look for email-related errors in the console output when making a registration request.

### Common Issues:

1. **"SMTP Authentication failed"**
   - Verify App Password is correct (no spaces)
   - Check 2-Step Verification is enabled
   - Regenerate App Password if needed

2. **"Connection timeout"**
   - Check internet connection
   - Verify firewall isn't blocking SMTP (port 587)
   - Try increasing EMAIL_TIMEOUT in settings.py

3. **"Connection refused"**
   - Check if Gmail SMTP is accessible
   - Some networks block SMTP ports
   - Try using a VPN or different network

4. **Email sent but not received**
   - Check spam/junk folder
   - Verify email address is correct
   - Check Gmail account settings

## Step 6: Production Recommendations

For production use:

1. **Use a professional email service**:
   - SendGrid (free tier: 100 emails/day)
   - Mailgun (free tier: 5,000 emails/month)
   - AWS SES
   - These services are more reliable than Gmail SMTP

2. **Use environment variables**:
   ```python
   import os
   EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
   EMAIL_BASE_URL = os.getenv('EMAIL_BASE_URL', None)
   ```

3. **Use HTTPS**:
   - Get SSL certificate
   - Update EMAIL_BASE_URL to use https://

## Quick Test Commands

```bash
# Test SMTP connection
python -c "import smtplib; s = smtplib.SMTP('smtp.gmail.com', 587); s.starttls(); print('SMTP OK')"

# Test email sending
python manage.py shell < test_email.py

# Check server is accessible
# From mobile device, open browser and go to: http://YOUR_IP:8000/admin/
```

## Current Configuration Check

Run this to verify your current setup:
```bash
python manage.py shell
```
```python
from django.conf import settings
print(f"Email Host: {settings.EMAIL_HOST}")
print(f"Email User: {settings.EMAIL_HOST_USER}")
print(f"Email Password Set: {'Yes' if settings.EMAIL_HOST_PASSWORD else 'No'}")
print(f"Email Base URL: {getattr(settings, 'EMAIL_BASE_URL', 'Not set (using request.build_absolute_uri)')}")
```

## Need Help?

1. Check Django server console for error messages
2. Verify email configuration in settings.py
3. Test email connection using test_email.py
4. Check Gmail account for received emails (including spam)
5. Verify network/firewall settings

