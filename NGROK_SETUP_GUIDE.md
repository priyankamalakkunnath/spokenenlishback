# Ngrok Setup Guide for Mobile Data Email Access

## Problem
When sending registration emails, the links use `http://127.0.0.1:8000` which doesn't work on mobile devices using mobile data. Ngrok creates a public URL that works from anywhere.

## Quick Setup

### Step 1: Install Ngrok

1. Download ngrok: https://ngrok.com/download
2. Extract the executable
3. Add to PATH (optional, or use full path)

### Step 2: Start Django Server

```bash
cd login
python manage.py runserver 0.0.0.0:8000
```

**Important**: Use `0.0.0.0:8000` (not `127.0.0.1:8000`) so ngrok can access it.

### Step 3: Start Ngrok

In a **new terminal window**:

```bash
ngrok http 8000
```

You'll see output like:
```
Forwarding  https://abc123.ngrok.io -> http://localhost:8000
```

**Copy the HTTPS URL** (e.g., `https://abc123.ngrok.io`)

### Step 4: Configure Django

#### Option A: Automatic (Recommended)

Run the setup script:
```bash
python ngrok_setup.py
```

This will automatically update `settings.py` with your ngrok URL.

#### Option B: Manual

1. Open `login/login/settings.py`
2. Find the line: `EMAIL_BASE_URL = None`
3. Replace with:
   ```python
   EMAIL_BASE_URL = 'https://abc123.ngrok.io'  # Your ngrok URL
   ```

### Step 5: Restart Django Server

Stop the server (Ctrl+C) and restart:
```bash
python manage.py runserver 0.0.0.0:8000
```

### Step 6: Test

1. Make a registration API call:
   ```bash
   POST http://127.0.0.1:8000/api/register/
   ```

2. Check the email - the registration link should now use the ngrok URL

3. Click the link on a mobile device - it should work!

## Important Notes

### Ngrok URL Changes
- **Free plan**: URL changes every time you restart ngrok
- **Solution**: Run `python ngrok_setup.py` again to update settings
- **Paid plan**: Get a static domain

### Keep Ngrok Running
- Ngrok must be running while testing
- If you close ngrok, the URL won't work
- Keep both Django server and ngrok running

### Security
- Ngrok exposes your local server to the internet
- Only use for development/testing
- Don't use in production without proper security

### Alternative: Use Your Public IP

If you don't want to use ngrok:

1. Find your public IP: https://whatismyipaddress.com/
2. Update `settings.py`:
   ```python
   EMAIL_BASE_URL = 'http://YOUR_PUBLIC_IP:8000'
   ```
3. Open port 8000 in firewall/router
4. Start server: `python manage.py runserver 0.0.0.0:8000`

## Troubleshooting

### "Ngrok is not running"
- Make sure ngrok is started: `ngrok http 8000`
- Check ngrok is accessible: Open http://127.0.0.1:4040 in browser

### "Connection refused" on mobile
- Make sure Django server is running on `0.0.0.0:8000` (not `127.0.0.1:8000`)
- Check ngrok is still running
- Verify EMAIL_BASE_URL is set correctly in settings.py

### Email link still uses localhost
- Restart Django server after updating settings.py
- Check EMAIL_BASE_URL is not None
- Verify the URL in the email response

### Ngrok URL changed
- Free ngrok URLs change on restart
- Run `python ngrok_setup.py` again to update
- Or manually update EMAIL_BASE_URL in settings.py

## Quick Commands

```bash
# Start Django (Terminal 1)
python manage.py runserver 0.0.0.0:8000

# Start Ngrok (Terminal 2)
ngrok http 8000

# Update settings (Terminal 3, after ngrok is running)
python ngrok_setup.py

# Test email
python manage.py test_email_send
```

## Production Recommendation

For production, don't use ngrok. Instead:

1. Deploy to a server (AWS, Heroku, DigitalOcean, etc.)
2. Use the server's domain name
3. Set EMAIL_BASE_URL to your production domain:
   ```python
   EMAIL_BASE_URL = 'https://yourdomain.com'
   ```

