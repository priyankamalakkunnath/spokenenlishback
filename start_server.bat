@echo off
echo ========================================
echo Starting Django Development Server
echo ========================================
echo.
echo Server will start at: http://127.0.0.1:8000
echo.
echo Press Ctrl+C to stop the server
echo.
cd /d "%~dp0"
python manage.py runserver
pause

