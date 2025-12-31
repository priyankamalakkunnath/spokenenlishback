"""
Test script to mark attendance via API
"""
import os
import django
import requests
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'login.settings')
django.setup()

from newlogin.models import Registration

# Get a completed registration
reg = Registration.objects.filter(status='completed').first()

if not reg:
    print("No completed registration found!")
    exit(1)

print("=" * 60)
print("Testing Mark Attendance API")
print("=" * 60)
print(f"Registration: {reg.name}")
print(f"Registration ID: {reg.registration_id}")
print(f"Email: {reg.email}")
print(f"Status: {reg.status}")
print()

# Create QR data
qr_data = f"Registration ID: {reg.registration_id}\nName: {reg.name}\nEmail: {reg.email}\nPhone: {reg.phone}"

print("QR Data to send:")
print(qr_data)
print()

# Test the API
url = "http://127.0.0.1:8000/api/mark-attendance/"
payload = {
    "qr_data": qr_data,
    "location": "Test Location",
    "notes": "Test from script"
}

print(f"Sending POST request to: {url}")
print(f"Payload: {json.dumps(payload, indent=2)}")
print()

try:
    response = requests.post(url, json=payload, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code in [200, 201]:
        print("\n✅ SUCCESS: Attendance marked!")
    else:
        print("\n❌ ERROR: Failed to mark attendance")
        
except requests.exceptions.ConnectionError:
    print("❌ ERROR: Could not connect to server. Is Django server running?")
except Exception as e:
    print(f"❌ ERROR: {str(e)}")

