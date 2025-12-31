"""
Test attendance marking for specific users: priyanka and aneesh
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
print("TESTING ATTENDANCE FOR PRIYANKA AND ANEESH")
print("=" * 70)

# Get registrations
priyanka = Registration.objects.filter(name__icontains='priyanka').first()
aneesh = Registration.objects.filter(name__icontains='aneesh').first()

users_to_test = []
if priyanka:
    users_to_test.append(('Priyanka', priyanka))
if aneesh:
    users_to_test.append(('Aneesh', aneesh))

if not users_to_test:
    print("❌ No registrations found for priyanka or aneesh!")
    exit(1)

today = timezone.now().date()
url = "http://127.0.0.1:8000/api/mark-attendance/"

for name, reg in users_to_test:
    print(f"\n{'=' * 70}")
    print(f"Testing: {name}")
    print(f"{'=' * 70}")
    
    print(f"\n📋 Registration Details:")
    print(f"   Name: {reg.name}")
    print(f"   Email: {reg.email}")
    print(f"   Registration ID: {reg.registration_id}")
    print(f"   Status: {reg.status}")
    print(f"   Phone: {reg.phone}")
    
    if reg.status != 'completed':
        print(f"\n⚠️  WARNING: Registration status is '{reg.status}', not 'completed'")
        print("   Attendance can only be marked for completed registrations!")
        continue
    
    # Check existing attendance
    existing = Attendance.objects.filter(registration=reg, date=today).first()
    if existing:
        print(f"\n⚠️  Attendance already marked today:")
        print(f"   ID: {existing.id}")
        print(f"   Date: {existing.date}")
        print(f"   Time: {existing.marked_at}")
        continue
    
    # Create QR data
    qr_data = f"Registration ID: {reg.registration_id}\nName: {reg.name}\nEmail: {reg.email}\nPhone: {reg.phone}"
    if reg.place:
        qr_data += f"\nPlace: {reg.place}"
    if reg.college:
        qr_data += f"\nCollege: {reg.college}"
    if reg.department:
        qr_data += f"\nDepartment: {reg.department}"
    
    print(f"\n📱 QR Code Data:")
    print("-" * 70)
    print(qr_data)
    print("-" * 70)
    
    # Test API
    payload = {
        "qr_data": qr_data,
        "location": "Test Location",
        "notes": f"Testing {name}"
    }
    
    print(f"\n🌐 Calling API...")
    try:
        response = requests.post(url, json=payload, timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        data = response.json()
        
        if response.status_code in [200, 201]:
            print(f"\n✅ SUCCESS!")
            if data.get('already_marked'):
                print("   Attendance was already marked for today")
            else:
                print("   Attendance marked successfully!")
            print(f"   Attendance ID: {data.get('attendance', {}).get('id')}")
            print(f"   Date: {data.get('attendance', {}).get('date')}")
            
            # Verify in database
            new_attendance = Attendance.objects.filter(registration=reg, date=today).first()
            if new_attendance:
                print(f"\n📊 Database Verification:")
                print(f"   ✅ Attendance found in database")
                print(f"   ID: {new_attendance.id}")
                print(f"   Date: {new_attendance.date}")
            else:
                print(f"\n⚠️  WARNING: Attendance not found in database after API call!")
        else:
            print(f"\n❌ ERROR:")
            print(f"   {data.get('error', 'Unknown error')}")
            if 'debug_info' in data:
                print(f"   Debug Info: {json.dumps(data['debug_info'], indent=2)}")
            print(f"\n   Full Response:")
            print(json.dumps(data, indent=2))
            
    except requests.exceptions.ConnectionError:
        print(f"\n❌ ERROR: Could not connect to server")
        print("   Make sure Django server is running on http://127.0.0.1:8000/")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

print(f"\n{'=' * 70}")
print("TEST COMPLETE")
print("=" * 70)

