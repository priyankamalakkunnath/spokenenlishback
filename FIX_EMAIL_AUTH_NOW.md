# Fix Email Authentication Error - URGENT

## Current Error:
```
SMTPAuthenticationError: (535, b'5.7.8 Username and Password not accepted')
```

## Problem:
The Gmail App Password in `settings.py` is **incorrect or expired**.

## ✅ Quick Fix Steps:

### Step 1: Generate New Gmail App Password

1. **Go to**: https://myaccount.google.com/apppasswords
2. **Sign in** with: `priyankamalakkunnath@gmail.com`
3. **Delete old password** (if you see any)
4. **Create NEW App Password**:
   - Select "Mail"
   - Select "Other (Custom name)"
   - Name: "Django Registration"
   - Click "Generate"
5. **Copy the 16-character password** (looks like: `abcd efgh ijkl mnop`)

### Step 2: Update settings.py

1. Open: `login/login/settings.py`
2. Find line 157: `EMAIL_HOST_PASSWORD = 'bhsvtumpwzqkzas'`
3. **Replace with your NEW 16-character password** (remove ALL spaces):
   ```python
   EMAIL_HOST_PASSWORD = 'abcdefghijklmnop'  # Your new 16-char password, NO SPACES
   ```
4. **Save the file**

### Step 3: Restart Django Server

1. Stop Django (Ctrl+C)
2. Start again:
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

### Step 4: Test

Make the registration API call again. The email should send successfully!

## ⚠️ Important:

- ✅ App Password must be **exactly 16 characters** (no spaces)
- ✅ 2-Step Verification **must be enabled** on Google account
- ✅ Use **App Password**, not regular Gmail password
- ✅ Remove ALL spaces when pasting into settings.py

## 🎉 Good News:

Your ngrok URL is working correctly! The registration URL shows:
```
https://intercivic-jerome-superscientifically.ngrok-free.dev/complete-registration/...
```

Once you fix the email password, everything will work perfectly!

