@echo off
echo ========================================
echo Starting Django with Ngrok Support
echo ========================================
echo.

echo Step 1: Starting Django server...
start "Django Server" cmd /k "python manage.py runserver 0.0.0.0:8000"

timeout /t 3 /nobreak >nul

echo Step 2: Starting Ngrok...
echo Please note the ngrok URL shown below
echo.
start "Ngrok" cmd /k "ngrok http 8000"

timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Check the ngrok window for your public URL
echo 2. Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
echo 3. Run: python ngrok_setup.py
echo 4. Or manually update EMAIL_BASE_URL in settings.py
echo.
echo Press any key to exit...
pause >nul

