# Email Setup Guide

## Gmail SMTP Configuration

To send emails from your Django application using Gmail, you need to:

### Step 1: Enable 2-Step Verification

1. Go to your Google Account: https://myaccount.google.com/
2. Click on **Security** in the left sidebar
3. Under "Signing in to Google", click **2-Step Verification**
4. Follow the prompts to enable 2-Step Verification

### Step 2: Generate App Password

**Direct Link:** https://myaccount.google.com/apppasswords

**OR follow these steps:**
1. Go to: https://myaccount.google.com/security
2. Under "Signing in to Google" section, click on **App Passwords**
3. If prompted, sign in again for security
4. On the App Passwords page:
   - Select **Mail** as the app
   - Select **Other (Custom name)** as the device
   - Enter a name like "Django Registration App"
   - Click **Generate**
5. Copy the 16-character password (it will look like: `abcd efgh ijkl mnop`)
   - **Important:** Remove all spaces when using it in settings.py

### Step 3: Update Settings

Open `login/login/settings.py` and update the email configuration:

```python
EMAIL_HOST_PASSWORD = 'your-16-character-app-password'  # Remove spaces from the password
```

**Important:** 
- Remove all spaces from the app password
- Never commit your app password to version control
- For production, use environment variables

### Step 4: Test Email Sending

1. Start your Django server: `python manage.py runserver`
2. Make a test registration API call
3. Check the email inbox for `priyankamalakkunnath@gmail.com`

### Troubleshooting

**Error: "Username and Password not accepted"**
- Make sure you're using an App Password, not your regular Gmail password
- Verify 2-Step Verification is enabled
- Check that there are no spaces in the password

**Error: "SMTP Authentication failed"**
- Double-check the EMAIL_HOST_USER matches your Gmail address
- Verify the App Password is correct
- Make sure "Less secure app access" is not required (App Passwords replace this)

**Emails going to spam:**
- Check spam/junk folder
- Add the sender email to contacts
- For production, consider using a professional email service (SendGrid, Mailgun, etc.)

### Alternative: Use Environment Variables (Recommended for Production)

Create a `.env` file (and add it to `.gitignore`):

```env
EMAIL_HOST_USER=priyankamalakkunnath@gmail.com
EMAIL_HOST_PASSWORD=your-app-password-here
```

Then update `settings.py`:

```python
import os
from dotenv import load_dotenv

load_dotenv()

EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', 'priyankamalakkunnath@gmail.com')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
```

Install python-dotenv: `pip install python-dotenv`

