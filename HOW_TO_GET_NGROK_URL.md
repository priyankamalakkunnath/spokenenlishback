# How to Get Ngrok URL

## Step-by-Step Guide

### Step 1: Start Django Server First

Open a terminal in your project folder and run:
```bash
python manage.py runserver 0.0.0.0:8000
```

**Keep this terminal open!** You should see:
```
Starting development server at http://0.0.0.0:8000/
```

### Step 2: Start Ngrok

**Option A: Using Batch File (Easiest)**

1. Make sure `start_ngrok.bat` has the correct path to your ngrok.exe
2. Double-click `start_ngrok.bat`
3. A window will open showing ngrok output

**Option B: Using Command Prompt**

1. Open a **NEW** Command Prompt or PowerShell window
2. Navigate to where ngrok.exe is located, OR use full path:
   ```bash
   # If ngrok is in PATH:
   ngrok http 8000
   
   # OR use full path:
   C:\Users\ANEESH\Downloads\ngrok.exe http 8000
   ```

### Step 3: Find Your Ngrok URL

After starting ngrok, you'll see output like this:

```
ngrok

Session Status                online
Account                       Your Account (Plan: Free)
Version                       3.x.x
Region                        United States (us)
Latency                       45ms
Web Interface                 http://127.0.0.1:4040
Forwarding                    https://abc123-def456.ngrok-free.app -> http://localhost:8000

Connections                   ttl     opn     rt1     rt5     p50     p90
                              0       0       0.00    0.00    0.00    0.00
```

**Your ngrok URL is the HTTPS URL shown in "Forwarding" line:**
```
https://abc123-def456.ngrok-free.app
```

**Copy this URL!** (It will be different for you)

### Step 4: View Ngrok Web Interface (Optional)

You can also see the URL in your browser:
1. Open: http://127.0.0.1:4040
2. You'll see ngrok's web interface
3. The URL is displayed at the top

### Step 5: Use the URL

**Option A: Automatic Setup**
```bash
python ngrok_setup.py
```
This will automatically detect and update settings.py

**Option B: Manual Setup**
1. Open `login/login/settings.py`
2. Find: `EMAIL_BASE_URL = None`
3. Replace with:
   ```python
   EMAIL_BASE_URL = 'https://abc123-def456.ngrok-free.app'  # Your ngrok URL
   ```

## Quick Visual Guide

```
┌─────────────────────────────────────┐
│  Terminal 1: Django Server         │
│  python manage.py runserver         │
│  0.0.0.0:8000                       │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  Terminal 2: Ngrok                  │
│  ngrok http 8000                    │
│                                     │
│  Forwarding:                        │
│  https://abc123.ngrok.io  ← COPY!  │
│  -> http://localhost:8000           │
└─────────────────────────────────────┘
```

## Important Notes

1. **Ngrok must be running** - Keep the ngrok window open
2. **URL changes** - Free ngrok URLs change each time you restart ngrok
3. **HTTPS URL** - Always use the HTTPS URL (not HTTP)
4. **Both must run** - Django and ngrok must both be running

## Troubleshooting

### "Port 8000 is already in use"
- Make sure Django is running on port 8000
- Or use different port: `ngrok http 8001` and update Django port

### "Can't find ngrok"
- Use full path: `C:\path\to\ngrok.exe http 8000`
- Or update `start_ngrok.bat` with correct path

### URL not showing
- Make sure ngrok started successfully
- Check for error messages in ngrok window
- Try opening http://127.0.0.1:4040 in browser

## Example

If your ngrok output shows:
```
Forwarding  https://abc123-def456.ngrok-free.app -> http://localhost:8000
```

Then your ngrok URL is:
```
https://abc123-def456.ngrok-free.app
```

Use this in `settings.py`:
```python
EMAIL_BASE_URL = 'https://abc123-def456.ngrok-free.app'
```

