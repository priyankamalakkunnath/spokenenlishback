"""
Get registration JSON data by email
Usage: python get_registration_json.py <email>
"""

import sys
import os
import django
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'login.settings')
django.setup()

from newlogin.models import Registration
from newlogin.serializers import RegistrationResponseSerializer

def get_registration_json(email):
    """Get registration data as JSON"""
    try:
        registration = Registration.objects.get(email=email)
        
        # Get all fields
        data = {
            "id": registration.id,
            "name": registration.name,
            "email": registration.email,
            "phone": registration.phone,
            "token": registration.token,
            "status": registration.status,
            "registration_id": registration.registration_id,
            "place": registration.place,
            "college": registration.college,
            "department": registration.department,
            "created_at": str(registration.created_at),
            "updated_at": str(registration.updated_at),
            "completed_at": str(registration.completed_at) if registration.completed_at else None,
            "qr_code_url": registration.qr_code.url if registration.qr_code else None
        }
        
        print("=" * 60)
        print("REGISTRATION JSON DATA")
        print("=" * 60)
        print(json.dumps(data, indent=2))
        print("=" * 60)
        return data
        
    except Registration.DoesNotExist:
        print("=" * 60)
        print("REGISTRATION NOT FOUND")
        print("=" * 60)
        print(f"No registration found for email: {email}")
        print("\nAvailable registrations:")
        all_regs = Registration.objects.all()
        for reg in all_regs:
            print(f"  - {reg.email} (Name: {reg.name})")
        print("=" * 60)
        return None

if __name__ == '__main__':
    if len(sys.argv) > 1:
        email = sys.argv[1]
        get_registration_json(email)
    else:
        # Default to priyankamalakkunnath@gmail.com
        get_registration_json('priyankamalakkunnath@gmail.com')

