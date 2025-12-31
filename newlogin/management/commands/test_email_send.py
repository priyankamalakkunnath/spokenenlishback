from django.core.management.base import BaseCommand
from django.core.mail import EmailMessage, get_connection
from django.conf import settings


class Command(BaseCommand):
    help = 'Test email sending functionality'

    def add_arguments(self, parser):
        parser.add_argument(
            '--email',
            type=str,
            default='priyankamalakkunnath@gmail.com',
            help='Email address to send test email to',
        )

    def handle(self, *args, **options):
        test_email = options['email']
        
        self.stdout.write("=" * 60)
        self.stdout.write(self.style.SUCCESS("TESTING EMAIL CONFIGURATION"))
        self.stdout.write("=" * 60)
        
        # Check settings
        self.stdout.write(f"\nEmail Backend: {settings.EMAIL_BACKEND}")
        self.stdout.write(f"Email Host: {settings.EMAIL_HOST}")
        self.stdout.write(f"Email Port: {settings.EMAIL_PORT}")
        self.stdout.write(f"Email Use TLS: {settings.EMAIL_USE_TLS}")
        self.stdout.write(f"Email User: {settings.EMAIL_HOST_USER}")
        password_set = 'Yes' if settings.EMAIL_HOST_PASSWORD else 'No'
        self.stdout.write(f"Email Password Set: {password_set}")
        self.stdout.write(f"From Email: {settings.DEFAULT_FROM_EMAIL}")
        self.stdout.write(f"Email Timeout: {getattr(settings, 'EMAIL_TIMEOUT', 'Not set')}")
        self.stdout.write(f"Email Base URL: {getattr(settings, 'EMAIL_BASE_URL', 'Not set (using request.build_absolute_uri)')}")
        
        # Test email
        self.stdout.write(f"\nSending test email to: {test_email}")
        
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
                to=[test_email],
            )
            email.connection = connection
            
            # Send email
            email.send()
            self.stdout.write(self.style.SUCCESS("\n✓ Email sent successfully!"))
            self.stdout.write(self.style.SUCCESS(f"✓ Check inbox: {test_email}"))
            self.stdout.write(self.style.SUCCESS("✓ Also check spam/junk folder"))
            return True
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"\n✗ Email sending failed!"))
            self.stdout.write(self.style.ERROR(f"  Error Type: {type(e).__name__}"))
            self.stdout.write(self.style.ERROR(f"  Error Message: {str(e)}"))
            self.stdout.write("\nTroubleshooting:")
            self.stdout.write("  1. Check EMAIL_HOST_PASSWORD in settings.py")
            self.stdout.write("  2. Verify Gmail App Password is correct (no spaces)")
            self.stdout.write("  3. Ensure 2-Step Verification is enabled")
            self.stdout.write("  4. Check internet connection")
            self.stdout.write("  5. Verify firewall/antivirus is not blocking SMTP")
            self.stdout.write("  6. See MOBILE_DATA_SETUP.md for more help")
            return False

