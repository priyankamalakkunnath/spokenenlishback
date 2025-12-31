# Quick Start: Ngrok for Mobile Data Email

## 🚀 Quick Setup (3 Steps)

### Step 1: Start Django Server
```bash
python manage.py runserver 0.0.0.0:8000
```
**Keep this terminal open!**

### Step 2: Start Ngrok (New Terminal)
```bash
ngrok http 8000
```
**Copy the HTTPS URL** (e.g., `https://abc123.ngrok.io`)

### Step 3: Update Settings
```bash
python ngrok_setup.py
```
Or manually edit `login/settings.py`:
```python
EMAIL_BASE_URL = 'https://abc123.ngrok.io'  # Your ngrok URL
```

### Step 4: Restart Django
Stop Django (Ctrl+C) and restart:
```bash
python manage.py runserver 0.0.0.0:8000
```

## ✅ Test

Make a registration API call:
```bash
POST http://127.0.0.1:8000/api/register/
```

The email will now contain a link that works on mobile data!

## 📝 Important Notes

- **Ngrok must be running** while testing
- **Django must use `0.0.0.0:8000`** (not `127.0.0.1:8000`)
- **Ngrok URL changes** on free plan (run `ngrok_setup.py` again)
- **Keep both terminals open** (Django + Ngrok)

## 🔧 Troubleshooting

**Email link still uses localhost?**
- Restart Django after updating settings
- Check EMAIL_BASE_URL is set correctly

**Ngrok not working?**
- Make sure ngrok is installed: https://ngrok.com/download
- Check Django is running on `0.0.0.0:8000`
- Verify ngrok is running: Open http://127.0.0.1:4040

**Need help?** See `NGROK_SETUP_GUIDE.md` for detailed instructions.

