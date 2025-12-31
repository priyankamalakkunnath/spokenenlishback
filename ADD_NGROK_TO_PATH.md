# How to Add Ngrok to PATH (Windows)

## Option 1: Add to PATH (Recommended - Use ngrok from anywhere)

### Step 1: Find Your Ngrok Location

1. Find where you extracted `ngrok.exe`
   - Common locations:
     - `C:\Users\ANEESH\Downloads\ngrok.exe`
     - `C:\ngrok\ngrok.exe`
     - `C:\Program Files\ngrok\ngrok.exe`
   - Or search for `ngrok.exe` in File Explorer

### Step 2: Add to PATH

**Method A: Using GUI (Easiest)**

1. **Copy ngrok.exe to a permanent location** (optional but recommended):
   - Create folder: `C:\ngrok\`
   - Copy `ngrok.exe` to `C:\ngrok\ngrok.exe`

2. **Add to PATH**:
   - Press `Win + R` (Windows key + R)
   - Type: `sysdm.cpl`
   - Press Enter
   - Click "Advanced" tab
   - Click "Environment Variables" button
   - Under "System variables" (bottom section), find "Path"
   - Click "Edit"
   - Click "New"
   - Add: `C:\ngrok` (or your ngrok folder path)
   - Click "OK" on all dialogs

3. **Restart your terminal/command prompt** (close and reopen)

4. **Test**:
   ```bash
   ngrok version
   ```

**Method B: Using PowerShell (Quick)**

1. Open PowerShell as Administrator (Right-click → Run as Administrator)

2. Run this command (replace path with your ngrok location):
   ```powershell
   [Environment]::SetEnvironmentVariable("Path", $env:Path + ";C:\ngrok", "Machine")
   ```

3. Restart terminal and test:
   ```bash
   ngrok version
   ```

## Option 2: Use Without PATH (No Setup Needed)

You don't need to add to PATH! You can use ngrok directly:

### Method A: Use Full Path

```bash
# Replace with your actual ngrok.exe location
C:\Users\ANEESH\Downloads\ngrok.exe http 8000
```

### Method B: Navigate to Ngrok Folder

```bash
# Go to folder where ngrok.exe is located
cd C:\Users\ANEESH\Downloads
ngrok.exe http 8000
```

### Method C: Create a Batch File (Easiest)

1. Create a file `start_ngrok.bat` in your project folder (`login` folder)
2. Add this content (replace path with your ngrok location):
   ```batch
   @echo off
   C:\Users\ANEESH\Downloads\ngrok.exe http 8000
   ```
3. Double-click `start_ngrok.bat` to start ngrok

## Which Method to Use?

- **Option 1 (Add to PATH)**: Best if you use ngrok frequently
- **Option 2 (Use directly)**: Best if you just want to test quickly

## Quick Test

After setup, test ngrok:
```bash
ngrok version
```

If you see version number, it's working! ✅

## For This Project

You can use ngrok **without adding to PATH**:

1. Find your `ngrok.exe` location
2. Use full path when starting:
   ```bash
   C:\path\to\ngrok.exe http 8000
   ```

Or create a simple batch file in the `login` folder to make it easier!

