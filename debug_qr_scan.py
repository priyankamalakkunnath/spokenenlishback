"""
Debug script to test QR code scanning and attendance marking
"""
import os
import django
import requests
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'login.settings')
django.setup()

from newlogin.models import Registration, Attendance
from django.utils import timezone

print("=" * 70)
print("QR CODE SCANNING DEBUG")
print("=" * 70)

# Get completed registration
reg = Registration.objects.filter(status='completed').first()

if not reg:
    print("❌ No completed registration found!")
    exit(1)

print(f"\n✅ Found registration:")
print(f"   Name: {reg.name}")
print(f"   Email: {reg.email}")
print(f"   Registration ID: {reg.registration_id}")
print(f"   Status: {reg.status}")

# Check existing attendance
today = timezone.now().date()
existing = Attendance.objects.filter(registration=reg, date=today).first()

if existing:
    print(f"\n⚠️  Attendance already marked today:")
    print(f"   ID: {existing.id}")
    print(f"   Date: {existing.date}")
    print(f"   Time: {existing.marked_at}")
    print(f"   Location: {existing.location}")
else:
    print(f"\n✅ No attendance marked for today")

# Create QR data
qr_data = f"Registration ID: {reg.registration_id}\nName: {reg.name}\nEmail: {reg.email}\nPhone: {reg.phone}"

print(f"\n📱 QR Code Data:")
print("-" * 70)
print(qr_data)
print("-" * 70)

# Test API
print(f"\n🌐 Testing API...")
url = "http://127.0.0.1:8000/api/mark-attendance/"
payload = {
    "qr_data": qr_data,
    "location": "Debug Test",
    "notes": "Testing from debug script"
}

print(f"   URL: {url}")
print(f"   Method: POST")
print(f"   Payload keys: {list(payload.keys())}")

try:
    response = requests.post(url, json=payload, timeout=10)
    print(f"\n📥 Response:")
    print(f"   Status Code: {response.status_code}")
    
    try:
        data = response.json()
        print(f"   Response Data:")
        print(json.dumps(data, indent=2))
        
        if response.status_code in [200, 201]:
            print(f"\n✅ SUCCESS!")
            if data.get('already_marked'):
                print("   Attendance was already marked for today")
            else:
                print("   Attendance marked successfully!")
                
            # Check database
            new_attendance = Attendance.objects.filter(registration=reg, date=today).first()
            if new_attendance:
                print(f"\n📊 Database Check:")
                print(f"   Attendance ID: {new_attendance.id}")
                print(f"   Date: {new_attendance.date}")
                print(f"   Time: {new_attendance.marked_at}")
        else:
            print(f"\n❌ ERROR: {data.get('error', 'Unknown error')}")
            if 'debug_info' in data:
                print(f"   Debug Info: {data['debug_info']}")
                
    except Exception as e:
        print(f"   Could not parse JSON: {e}")
        print(f"   Raw response: {response.text[:500]}")
        
except requests.exceptions.ConnectionError:
    print(f"\n❌ ERROR: Could not connect to server")
    print("   Make sure Django server is running on http://127.0.0.1:8000/")
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")

print("\n" + "=" * 70)

