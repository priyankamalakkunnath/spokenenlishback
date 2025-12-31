#!/bin/bash

echo "========================================"
echo "Starting Django with Ngrok Support"
echo "========================================"
echo ""

echo "Step 1: Starting Django server..."
python manage.py runserver 0.0.0.0:8000 &
DJANGO_PID=$!

sleep 3

echo "Step 2: Starting Ngrok..."
echo "Please note the ngrok URL shown below"
echo ""
ngrok http 8000 &
NGROK_PID=$!

sleep 5

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Check the ngrok output for your public URL"
echo "2. Copy the HTTPS URL (e.g., https://abc123.ngrok.io)"
echo "3. Run: python ngrok_setup.py"
echo "4. Or manually update EMAIL_BASE_URL in settings.py"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Wait for user interrupt
wait

