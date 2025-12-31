from django.db import models
import uuid
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password


class SystemSettings(models.Model):
    """
    Global mode settings for registration and attendance (QR vs Face).
    Exposed via /api/mode-settings/ endpoint.
    """

    MODE_CHOICES = (
        ("qr", "QR Code Only"),
        ("face", "Face Recognition Only"),
    )

    registration_mode = models.CharField(
        max_length=10,
        choices=MODE_CHOICES,
        default="qr",
        help_text="How users register: QR (email link) or face recognition.",
    )
    attendance_mode = models.CharField(
        max_length=10,
        choices=MODE_CHOICES,
        default="qr",
        help_text="How attendance is marked: QR or face recognition.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "System Settings"
        verbose_name_plural = "System Settings"

    def __str__(self):
        return "System Settings"

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(id=1)
        return obj


class Campaign(models.Model):
    """
    Campaign model to manage registration periods with start and end dates.
    """
    name = models.CharField(max_length=200, verbose_name="Campaign Name")
    registration_start = models.DateTimeField(verbose_name="Registration Start")
    registration_end = models.DateTimeField(verbose_name="Registration End")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Campaign'
        verbose_name_plural = 'Campaigns'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.registration_start.date()} - {self.registration_end.date()})"
    
    def is_registration_open(self):
        """Check if registration is currently open"""
        now = timezone.now()
        return self.registration_start <= now <= self.registration_end
    
    def is_registration_closed(self):
        """Check if registration is closed"""
        now = timezone.now()
        return now > self.registration_end


class Registration(models.Model):
    STATUS_CHOICES = [
        ('initial', 'Initial Registration'),
        ('email_sent', 'Email Sent'),
        ('completed', 'Registration Completed'),
    ]
    
    # Campaign relationship
    campaign = models.ForeignKey(Campaign, on_delete=models.SET_NULL, null=True, blank=True, related_name='registrations', verbose_name="Campaign")
    
    # Initial registration fields
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    token = models.CharField(max_length=100, unique=True, default=uuid.uuid4)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='initial')
    
    # Complete registration fields
    place = models.CharField(max_length=200, blank=True, null=True)
    college = models.CharField(max_length=200, blank=True, null=True)
    department = models.CharField(max_length=200, blank=True, null=True)
    
    # Legacy fields (kept for backward compatibility)
    address = models.TextField(blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    occupation = models.CharField(max_length=100, blank=True, null=True)
    emergency_contact = models.CharField(max_length=100, blank=True, null=True)
    emergency_phone = models.CharField(max_length=20, blank=True, null=True)
    
    # QR Code
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True)
    registration_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    
    # Face Recognition (MediaPipe)
    face_image_data = models.TextField(blank=True, null=True, help_text="JSON-encoded face embedding from MediaPipe")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.name} - {self.email}"
    
    def save(self, *args, **kwargs):
        if not self.token:
            self.token = str(uuid.uuid4())
        if not self.registration_id and self.status == 'completed':
            self.registration_id = f"REG-{self.id:06d}"
        super().save(*args, **kwargs)


class Attendance(models.Model):
    """
    Attendance model to track when registrations are scanned
    """
    registration = models.ForeignKey(Registration, on_delete=models.CASCADE, related_name='attendances')
    marked_at = models.DateTimeField(auto_now_add=True)
    date = models.DateField()  # Set explicitly in view to avoid timezone issues
    location = models.CharField(max_length=200, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name_plural = 'Attendances'
        unique_together = ['registration', 'date']  # One attendance per day per registration
        ordering = ['-marked_at']
    
    def __str__(self):
        return f"{self.registration.name} - {self.date} - {self.marked_at.strftime('%H:%M:%S')}"


class College(models.Model):
    """
    College model to store college registration information
    """
    collagename = models.CharField(max_length=200, verbose_name="College Name")
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=128)  # Store hashed password
    phone = models.CharField(max_length=20)
    email = models.EmailField(unique=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'College'
        verbose_name_plural = 'Colleges'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.collagename} - {self.username}"
    
    def save(self, *args, **kwargs):
        # Hash password if it's being set and not already hashed
        if self.password and not self.password.startswith('pbkdf2_'):
            self.password = make_password(self.password)
        super().save(*args, **kwargs)
    
    def check_password(self, raw_password):
        """Check if the provided password matches the stored password"""
        return check_password(raw_password, self.password)


class Program(models.Model):
    """
    Program model to store important program days.

    Fields:
    - collageday:  Day related to college events
    - arts_day:    Day related to arts events
    - english_day: Day related to English events
    """
    collageday = models.CharField(max_length=100)
    arts_day = models.CharField(max_length=100)
    english_day = models.CharField(max_length=100)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Program"
        verbose_name_plural = "Programs"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Program(collageday={self.collageday}, arts_day={self.arts_day}, english_day={self.english_day})"


class ProgramReview(models.Model):
    """
    Program review submitted by a participant when downloading the certificate.
    One review per registration.
    """
    registration = models.OneToOneField(
        Registration,
        on_delete=models.CASCADE,
        related_name="program_review",
    )

    # Rating fields: 1 (Strongly Disagree) to 5 (Strongly Agree)
    q1_overall_quality = models.PositiveSmallIntegerField()
    q2_content_quality = models.PositiveSmallIntegerField()
    q3_pace_appropriateness = models.PositiveSmallIntegerField()
    q4_trainer_clarity = models.PositiveSmallIntegerField()
    q5_trainer_engagement = models.PositiveSmallIntegerField()
    q6_materials_usefulness = models.PositiveSmallIntegerField()
    q7_confidence_apply = models.PositiveSmallIntegerField()

    suggestions = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Program Review"
        verbose_name_plural = "Program Reviews"

    def __str__(self):
        return f"ProgramReview for {self.registration.registration_id or self.registration.id}"
