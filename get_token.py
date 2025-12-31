"""
Get registration token by email
Usage: python get_token.py <email>
"""

import sys
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'login.settings')
django.setup()

from newlogin.models import Registration

def get_token_by_email(email):
    """Get token for a given email"""
    try:
        registration = Registration.objects.get(email=email)
        print("=" * 60)
        print("REGISTRATION FOUND")
        print("=" * 60)
        print(f"Email: {registration.email}")
        print(f"Name: {registration.name}")
        print(f"Token: {registration.token}")
        print(f"Status: {registration.status}")
        print(f"Registration ID: {registration.registration_id}")
        print(f"Created: {registration.created_at}")
        print("=" * 60)
        return registration.token
    except Registration.DoesNotExist:
        print("=" * 60)
        print("REGISTRATION NOT FOUND")
        print("=" * 60)
        print(f"No registration found for email: {email}")
        print("\nAvailable registrations:")
        all_regs = Registration.objects.all()
        for reg in all_regs:
            print(f"  - {reg.email} (Token: {reg.token})")
        print("=" * 60)
        return None

if __name__ == '__main__':
    if len(sys.argv) > 1:
        email = sys.argv[1]
        get_token_by_email(email)
    else:
        print("Usage: python get_token.py <email>")
        print("\nExample: python get_token.py priyankamalakkunnath@gmail.com")

