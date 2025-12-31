# Quick Ngrok Guide - No PATH Setup Needed!

## ✅ You DON'T Need to Add Ngrok to PATH!

You can use ngrok directly without adding it to PATH. Here's how:

## Method 1: Use the Batch File (Easiest)

1. **Find your ngrok.exe location**
   - Check: `C:\Users\ANEESH\Downloads\ngrok.exe`
   - Or search for `ngrok.exe` in File Explorer

2. **Edit `start_ngrok.bat`** in this folder:
   - Open `start_ngrok.bat` in Notepad
   - Update the path on line 15:
     ```batch
     set NGROK_PATH=C:\Users\ANEESH\Downloads\ngrok.exe
     ```
   - Replace with YOUR actual ngrok.exe location
   - Save the file

3. **Double-click `start_ngrok.bat`** to start ngrok!

## Method 2: Use Full Path Directly

1. **Find your ngrok.exe location**
   - Example: `C:\Users\ANEESH\Downloads\ngrok.exe`

2. **Open Command Prompt** and run:
   ```bash
   C:\Users\ANEESH\Downloads\ngrok.exe http 8000
   ```
   (Replace with your actual path)

## Method 3: Navigate to Ngrok Folder

1. **Open Command Prompt**
2. **Navigate to ngrok folder**:
   ```bash
   cd C:\Users\ANEESH\Downloads
   ```
3. **Run ngrok**:
   ```bash
   ngrok.exe http 8000
   ```

## Complete Setup Steps

### Step 1: Start Django
```bash
python manage.py runserver 0.0.0.0:8000
```

### Step 2: Start Ngrok (Choose one method above)

### Step 3: Copy the Ngrok URL
You'll see something like:
```
Forwarding  https://abc123.ngrok.io -> http://localhost:8000
```
Copy the HTTPS URL: `https://abc123.ngrok.io`

### Step 4: Update Settings
Run:
```bash
python ngrok_setup.py
```
Or manually edit `login/settings.py`:
```python
EMAIL_BASE_URL = 'https://abc123.ngrok.io'  # Your ngrok URL
```

### Step 5: Restart Django
Stop (Ctrl+C) and restart:
```bash
python manage.py runserver 0.0.0.0:8000
```

## That's It! 🎉

You can use ngrok without adding it to PATH. Just use the full path or the batch file!

## Need Help Finding Ngrok?

1. Open File Explorer
2. Search for: `ngrok.exe`
3. Note the full path (e.g., `C:\Users\ANEESH\Downloads\ngrok.exe`)
4. Use that path in the batch file or command

