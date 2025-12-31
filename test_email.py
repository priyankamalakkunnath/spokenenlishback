"""
Test script to verify email sending functionality
Run this with: python manage.py shell < test_email.py
Or: python manage.py shell, then copy-paste the code
"""

from django.core.mail import send_mail, EmailMessage, get_connection
from django.conf import settings
import sys

def test_email():
    print("=" * 60)
    print("TESTING EMAIL CONFIGURATION")
    print("=" * 60)
    
    # Check settings
    print(f"\nEmail Backend: {settings.EMAIL_BACKEND}")
    print(f"Email Host: {settings.EMAIL_HOST}")
    print(f"Email Port: {settings.EMAIL_PORT}")
    print(f"Email Use TLS: {settings.EMAIL_USE_TLS}")
    print(f"Email User: {settings.EMAIL_HOST_USER}")
    print(f"Email Password: {'*' * len(settings.EMAIL_HOST_PASSWORD) if settings.EMAIL_HOST_PASSWORD else 'NOT SET'}")
    print(f"From Email: {settings.DEFAULT_FROM_EMAIL}")
    print(f"Email Timeout: {getattr(settings, 'EMAIL_TIMEOUT', 'Not set')}")
    
    # Test email
    test_email_address = 'priyankamalakkunnath@gmail.com'
    print(f"\nSending test email to: {test_email_address}")
    
    try:
        # Create connection with timeout
        connection = get_connection(
            fail_silently=False,
            timeout=getattr(settings, 'EMAIL_TIMEOUT', 30)
        )
        
        # Create email
        email = EmailMessage(
            subject='Test Email - Registration System',
            body='This is a test email from the registration system. If you receive this, email configuration is working correctly!',
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[test_email_address],
        )
        email.connection = connection
        
        # Send email
        email.send()
        print("✓ Email sent successfully!")
        print(f"✓ Check inbox: {test_email_address}")
        return True
        
    except Exception as e:
        print(f"\n✗ Email sending failed!")
        print(f"  Error Type: {type(e).__name__}")
        print(f"  Error Message: {str(e)}")
        print("\nTroubleshooting:")
        print("  1. Check EMAIL_HOST_PASSWORD in settings.py")
        print("  2. Verify Gmail App Password is correct")
        print("  3. Ensure 2-Step Verification is enabled")
        print("  4. Check internet connection")
        print("  5. Verify firewall/antivirus is not blocking SMTP")
        return False

if __name__ == '__main__':
    # This can be run directly with: python manage.py shell < test_email.py
    test_email()

