# Email Fix Guide - Quick Steps

## Current Issue: SMTP Authentication Error

The email test shows: `SMTPAuthenticationError: Username and Password not accepted`

## Quick Fix Steps:

### Step 1: Verify/Regenerate Gmail App Password

1. **Go to**: https://myaccount.google.com/apppasswords
2. **Sign in** with your Google account
3. **Delete the old app password** (if you see "Django Registration App" or similar)
4. **Create a new App Password**:
   - Select "Mail"
   - Select "Other (Custom name)"
   - Enter name: "Django Registration"
   - Click "Generate"
5. **Copy the 16-character password** (it will look like: `abcd efgh ijkl mnop`)

### Step 2: Update settings.py

1. Open `login/login/settings.py`
2. Find line 157: `EMAIL_HOST_PASSWORD = 'bhsvtumpwzqkzas'`
3. Replace with your NEW App Password (remove all spaces):
   ```python
   EMAIL_HOST_PASSWORD = 'your-new-16-char-password-no-spaces'
   ```

### Step 3: Test Email

Run this command:
```bash
python manage.py test_email_send
```

You should see:
```
✓ Email sent successfully!
✓ Check inbox: priyankamalakkunnath@gmail.com
```

### Step 4: Test Registration API

1. Start your server:
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

2. Make a registration request (using Postman, curl, or your frontend):
   ```bash
   curl -X POST http://localhost:8000/api/register/ \
        -H "Content-Type: application/json" \
        -d '{"name": "Test User", "email": "priyankamalakkunnath@gmail.com", "phone": "+1234567890"}'
   ```

3. Check the email inbox for the registration link

## For Mobile Data Access:

### Option 1: Use ngrok (Easiest for Testing)

1. Install ngrok: https://ngrok.com/download
2. Start Django server:
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```
3. In another terminal:
   ```bash
   ngrok http 8000
   ```
4. Copy the ngrok URL (e.g., `https://abc123.ngrok.io`)
5. Update `settings.py`:
   ```python
   EMAIL_BASE_URL = 'https://abc123.ngrok.io'
   ```

### Option 2: Use Your Public IP

1. Find your public IP: https://whatismyipaddress.com/
2. Update `settings.py`:
   ```python
   EMAIL_BASE_URL = 'http://YOUR_PUBLIC_IP:8000'
   ```
3. Make sure port 8000 is open in firewall/router

## Important Notes:

- **App Password must have NO SPACES** when pasted into settings.py
- **2-Step Verification must be enabled** on your Google account
- **Check spam folder** if email doesn't arrive
- **Test email first** using `python manage.py test_email_send` before testing registration

## Still Not Working?

1. **Verify 2-Step Verification is enabled**:
   - Go to: https://myaccount.google.com/security
   - Check "2-Step Verification" is ON

2. **Check App Password**:
   - Make sure you're using App Password, not regular password
   - Verify no spaces in settings.py
   - Try regenerating the App Password

3. **Check Network**:
   - Some networks block SMTP port 587
   - Try different network (WiFi vs Mobile Data)
   - Check firewall settings

4. **Check Django Console**:
   - Look for detailed error messages
   - The error will show what's wrong

## Success Indicators:

✅ `python manage.py test_email_send` shows "Email sent successfully!"
✅ Email arrives in inbox (check spam too)
✅ Registration API sends email with link
✅ Link in email works when clicked

