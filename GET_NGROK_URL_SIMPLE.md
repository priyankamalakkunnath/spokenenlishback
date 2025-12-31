# How to Get Ngrok URL - Simple Guide

## 🎯 Method 1: Automatic Script (Easiest!)

After starting ngrok, run this command:

```bash
python get_ngrok_url.py
```

This will automatically fetch and display your ngrok URL!

## 🌐 Method 2: Web Interface

1. **Start ngrok** (double-click `start_ngrok.bat`)

2. **Open this link in your browser:**
   ```
   http://127.0.0.1:4040
   ```

3. **Copy the HTTPS URL** shown at the top of the page

## 💻 Method 3: Terminal Output

When you start ngrok, look at the terminal output:

```
ngrok

Session Status                online
Forwarding                    https://abc123.ngrok.io -> http://localhost:8000
                                                      ↑
                                            THIS IS YOUR URL!
```

Copy the HTTPS URL from the "Forwarding" line.

## 📋 Step-by-Step (Recommended)

### Step 1: Start Django
```bash
python manage.py runserver 0.0.0.0:8000
```

### Step 2: Start Ngrok
Double-click `start_ngrok.bat`

### Step 3: Get URL
Run:
```bash
python get_ngrok_url.py
```

### Step 4: Use the URL
Run:
```bash
python ngrok_setup.py
```

This automatically updates settings.py!

## 🔗 Direct Links

- **Ngrok Web Interface**: http://127.0.0.1:4040
- **Ngrok API**: http://127.0.0.1:4040/api/tunnels

## ⚠️ Important

**Ngrok must be running** before you can get the URL!

If you get an error:
1. Make sure ngrok is started (double-click `start_ngrok.bat`)
2. Wait a few seconds
3. Run `python get_ngrok_url.py` again

## ✅ Quick Test

1. Start ngrok
2. Run: `python get_ngrok_url.py`
3. Copy the URL shown
4. Done!

