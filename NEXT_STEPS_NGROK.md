# Next Steps: Ngrok Setup (After Download)

## ✅ Step 1: Extract Ngrok (If needed)

If you downloaded a ZIP file:
1. Extract `ngrok.exe` (Windows) or `ngrok` (Mac/Linux)
2. Note the location where you extracted it

## ✅ Step 2: Add Ngrok to PATH (Optional but Recommended)

### Windows:
1. Copy `ngrok.exe` to a folder like `C:\ngrok\`
2. Add to PATH:
   - Press `Win + R`, type `sysdm.cpl`, press Enter
   - Go to "Advanced" tab → "Environment Variables"
   - Under "System Variables", find "Path" → Edit
   - Add: `C:\ngrok\` (or your ngrok folder)
   - Click OK on all dialogs

**OR** use ngrok from its folder location

### Mac/Linux:
```bash
# Move to /usr/local/bin (requires sudo)
sudo mv ngrok /usr/local/bin/
```

## ✅ Step 3: Verify Ngrok Installation

Open a new terminal/command prompt and run:
```bash
ngrok version
```

You should see the version number. If you get "command not found", ngrok is not in PATH - use the full path instead.

## ✅ Step 4: Start Django Server

In your project directory (`login` folder):
```bash
cd C:\Users\ANEESH\Desktop\englishback\login
python manage.py runserver 0.0.0.0:8000
```

**IMPORTANT**: 
- Use `0.0.0.0:8000` (NOT `127.0.0.1:8000`)
- Keep this terminal window open!

You should see:
```
Starting development server at http://0.0.0.0:8000/
```

## ✅ Step 5: Start Ngrok (New Terminal Window)

Open a **NEW** terminal/command prompt window and run:

```bash
ngrok http 8000
```

You'll see output like:
```
ngrok

Session Status                online
Account                       (your account)
Version                       (version)
Region                        (region)
Latency                       (latency)
Web Interface                 http://127.0.0.1:4040
Forwarding                    https://abc123.ngrok.io -> http://localhost:8000

Connections                   ttl     opn     rt1     rt5     p50     p90
                              0       0       0.00    0.00    0.00    0.00
```

**COPY THE HTTPS URL** (e.g., `https://abc123.ngrok.io`)

**Keep this terminal open!**

## ✅ Step 6: Configure Django Settings

### Option A: Automatic (Easiest)

In a **third terminal window**, run:
```bash
cd C:\Users\ANEESH\Desktop\englishback\login
python ngrok_setup.py
```

This will automatically update `settings.py` with your ngrok URL.

### Option B: Manual

1. Open `login/login/settings.py`
2. Find the line: `EMAIL_BASE_URL = None`
3. Replace with your ngrok URL:
   ```python
   EMAIL_BASE_URL = 'https://abc123.ngrok.io'  # Replace with YOUR ngrok URL
   ```
4. Save the file

## ✅ Step 7: Restart Django Server

1. Go back to the Django terminal
2. Press `Ctrl + C` to stop the server
3. Start it again:
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

## ✅ Step 8: Test It!

### Test 1: Check Ngrok Web Interface
Open in browser: http://127.0.0.1:4040
You should see ngrok's web interface showing requests.

### Test 2: Test Registration API
Make a POST request to:
```
POST http://127.0.0.1:8000/api/register/
```

Body:
```json
{
    "name": "Test User",
    "email": "priyankamalakkunnath@gmail.com",
    "phone": "+1234567890"
}
```

### Test 3: Check Email
- Check the email inbox
- The registration link should now use your ngrok URL
- Click the link on a mobile device - it should work!

## 📋 Quick Reference

**Terminal 1 (Django):**
```bash
python manage.py runserver 0.0.0.0:8000
```

**Terminal 2 (Ngrok):**
```bash
ngrok http 8000
```

**Terminal 3 (Setup - one time):**
```bash
python ngrok_setup.py
```

## ⚠️ Important Notes

1. **Keep both Django and Ngrok running** while testing
2. **Ngrok URL changes** on free plan when you restart ngrok
3. **If ngrok URL changes**, run `python ngrok_setup.py` again
4. **Django must use `0.0.0.0:8000`** (not `127.0.0.1:8000`)

## 🐛 Troubleshooting

### "ngrok: command not found"
- Use full path to ngrok.exe
- Or add ngrok to PATH (see Step 2)

### "Address already in use"
- Port 8000 is already in use
- Stop other Django servers
- Or use different port: `ngrok http 8001` and `runserver 0.0.0.0:8001`

### "Connection refused" on mobile
- Make sure Django is running on `0.0.0.0:8000`
- Verify ngrok is still running
- Check EMAIL_BASE_URL in settings.py

### Email link still uses localhost
- Restart Django after updating settings
- Verify EMAIL_BASE_URL is set correctly

## 🎉 Success!

Once set up, your registration emails will contain links that work on mobile data!

