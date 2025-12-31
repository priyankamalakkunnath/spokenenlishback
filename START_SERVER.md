# How to Start the Django Server

## Quick Start

### Option 1: Using Batch File (Windows)
Double-click `start_server.bat` or run:
```bash
start_server.bat
```

### Option 2: Using Command Line
Open PowerShell or Command Prompt in the `login` directory and run:
```bash
python manage.py runserver
```

### Option 3: Using Python
```bash
cd login
python manage.py runserver
```

## Server URL

Once started, the server will be available at:
- **Main URL**: http://127.0.0.1:8000/
- **API Endpoints**: http://127.0.0.1:8000/api/
- **QR Scanner**: http://127.0.0.1:8000/qr-scanner/
- **View Attendance**: http://127.0.0.1:8000/view-attendance/
- **Test Attendance**: http://127.0.0.1:8000/test-attendance/

## Verify Server is Running

After starting, you should see:
```
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

## Troubleshooting

### Port Already in Use
If you get "port 8000 is already in use", either:
1. Stop the existing server (Ctrl+C)
2. Use a different port: `python manage.py runserver 8001`

### Python Not Found
Make sure Python is installed and in your PATH:
```bash
python --version
```

### Module Not Found
Install dependencies:
```bash
pip install -r requirements.txt
```

## Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

