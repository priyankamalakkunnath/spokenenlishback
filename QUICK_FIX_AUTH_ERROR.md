# Quick Fix: SMTP Authentication Error (530)

## Current Error:
```
SMTPSenderRefused: (530, b'5.7.0 Authentication Required...')
```

## Root Cause:
The Gmail App Password in `settings.py` is **incorrect or incomplete**.
- Current password length: **15 characters**
- Required: **16 characters** (Gmail App Passwords are always 16 chars)

## Quick Fix Steps:

### Step 1: Generate New Gmail App Password

1. **Go to**: https://myaccount.google.com/apppasswords
2. **Sign in** with `priyankamalakkunnath@gmail.com`
3. **Delete old password** (if exists)
4. **Create new App Password**:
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

Make a POST request to:
```
POST http://127.0.0.1:8000/api/register/
```

Body:
```json
{
    "name": "priyanka",
    "email": "priyankamalakkunnath@gmail.com",
    "phone": "+1234567890"
}
```

Expected response (success):
```json
{
    "message": "Registration initiated successfully. Please check your email to complete registration.",
    "token": "...",
    "registration": {...}
}
```

## Important Notes:

- ✅ App Password must be **exactly 16 characters** (no spaces)
- ✅ 2-Step Verification **must be enabled** on Google account
- ✅ Use **App Password**, not regular Gmail password
- ✅ Check **spam folder** if email doesn't arrive

## Still Not Working?

1. **Verify 2-Step Verification**:
   - Go to: https://myaccount.google.com/security
   - Ensure "2-Step Verification" is ON

2. **Check Password**:
   - Must be 16 characters
   - No spaces when pasted into settings.py
   - Generated from App Passwords page (not regular password)

3. **Test Connection**:
   ```bash
   python manage.py test_email_send
   ```

4. **Check Console Output**:
   - Look for detailed error messages
   - The error will show what's wrong

## Success Indicators:

✅ `test_email_send` shows "Email sent successfully!"
✅ Email arrives in inbox (check spam too)
✅ Registration API returns success message (no email_error)
✅ Registration URL is included in response

