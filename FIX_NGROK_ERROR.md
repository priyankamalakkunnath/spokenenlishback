# Fix: "ngrok is not recognized" Error

## Why This Error Happens

The error `'ngrok' is not recognized as an internal or external command` means:
- Ngrok is **not in your system PATH**
- Windows can't find `ngrok.exe` when you type `ngrok`

## Solution: Use Full Path

I found your ngrok.exe at:
```
C:\Users\ANEESH\Desktop\django\programmers\campback\login\ngrok.exe
```

## Method 1: Use the Batch File (Easiest) ✅

I've updated `start_ngrok.bat` with your ngrok path. Just:

1. **Double-click `start_ngrok.bat`** in the `login` folder
2. Ngrok will start automatically!

## Method 2: Use Full Path in Command Prompt

Open Command Prompt and run:

```bash
C:\Users\ANEESH\Desktop\django\programmers\campback\login\ngrok.exe http 8000
```

## Method 3: Copy Ngrok to Current Folder

1. Copy `ngrok.exe` from:
   ```
   C:\Users\ANEESH\Desktop\django\programmers\campback\login\ngrok.exe
   ```
2. Paste it into:
   ```
   C:\Users\ANEESH\Desktop\englishback\login\ngrok.exe
   ```
3. Then you can run: `ngrok.exe http 8000`

## Method 4: Add to PATH (Optional)

If you want to use `ngrok` command from anywhere:

1. Press `Win + R`
2. Type: `sysdm.cpl` → Enter
3. Click "Advanced" tab → "Environment Variables"
4. Under "System variables", find "Path" → "Edit"
5. Click "New"
6. Add: `C:\Users\ANEESH\Desktop\django\programmers\campback\login`
7. Click OK on all dialogs
8. **Restart Command Prompt**
9. Now you can use: `ngrok http 8000`

## Quick Test

After using any method above, you should see:

```
ngrok

Session Status                online
Forwarding                    https://abc123.ngrok.io -> http://localhost:8000
```

**Copy the HTTPS URL!**

## Recommended: Use the Batch File

Just double-click `start_ngrok.bat` - it's already configured! ✅

