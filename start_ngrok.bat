@echo off
echo ========================================
echo Starting Ngrok
echo ========================================
echo.

REM ========================================
REM IMPORTANT: Update the path below to your ngrok.exe location
REM ========================================
REM Common locations:
REM   C:\Users\YOUR_USERNAME\Downloads\ngrok.exe
REM   C:\ngrok\ngrok.exe
REM   C:\Program Files\ngrok\ngrok.exe

REM Replace this path with your actual ngrok.exe location:
REM Option 1: Use ngrok in project folder (if you copied it here)
set NGROK_PATH=%~dp0ngrok\ngrok.exe
REM Option 2: Use ngrok from a simple location (uncomment if using this)
REM set NGROK_PATH=C:\ngrok\ngrok.exe

REM Check if ngrok exists
if not exist "%NGROK_PATH%" (
    echo ERROR: Ngrok not found at: %NGROK_PATH%
    echo.
    echo Please update NGROK_PATH in this file with your ngrok.exe location
    echo.
    pause
    exit /b 1
)

echo Starting ngrok on port 8000...
echo.
echo Your ngrok URL will appear below.
echo Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
echo.
echo Press Ctrl+C to stop ngrok
echo.

"%NGROK_PATH%" http 8000

pause

