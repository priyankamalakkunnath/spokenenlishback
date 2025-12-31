from rest_framework import serializers
from .models import Registration, Attendance, College, Program, Campaign, ProgramReview, SystemSettings


class InitialRegistrationSerializer(serializers.ModelSerializer):
    face_image = serializers.CharField(
        required=False,
        write_only=True,
        help_text="Base64 encoded face image (required for face mode)."
    )
    
    class Meta:
        model = Registration
        fields = ['name', 'email', 'phone', 'face_image']
        
    def validate_email(self, value):
        if Registration.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered.")
        return value
    
    def create(self, validated_data):
        # Remove face_image from validated_data as it's not a model field
        # It will be handled separately in the view
        validated_data.pop('face_image', None)
        return super().create(validated_data)


class CompleteRegistrationSerializer(serializers.ModelSerializer):
    face_image = serializers.CharField(
        required=False,
        write_only=True,
        help_text="Base64 encoded face image (for face mode)."
    )
    
    class Meta:
        model = Registration
        fields = ['name', 'email', 'phone', 'place', 'college', 'department', 'face_image']
        
    def validate_email(self, value):
        # Allow updating email if it's the same registration
        return value
    
    def update(self, instance, validated_data):
        # Remove face_image from validated_data as it's not a model field
        # It will be handled separately in the view
        validated_data.pop('face_image', None)
        return super().update(instance, validated_data)


class RegistrationResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Registration
        fields = ['id', 'name', 'email', 'phone', 'token', 'status', 
                  'registration_id', 'created_at']


class AttendanceSerializer(serializers.ModelSerializer):
    registration_name = serializers.CharField(source='registration.name', read_only=True)
    registration_id = serializers.CharField(source='registration.registration_id', read_only=True)
    registration_email = serializers.CharField(source='registration.email', read_only=True)
    
    class Meta:
        model = Attendance
        fields = ['id', 'registration', 'registration_name', 'registration_id', 
                  'registration_email', 'marked_at', 'date', 'location', 'notes']
        read_only_fields = ['marked_at', 'date']


class AttendanceMarkSerializer(serializers.Serializer):
    """
    Serializer for marking attendance via QR code scan or face recognition
    """
    registration_id = serializers.CharField(required=False, help_text="Registration ID from QR code")
    token = serializers.CharField(required=False, help_text="Registration token from QR code")
    qr_data = serializers.CharField(required=False, help_text="Full QR code data string")
    face_image = serializers.CharField(required=False, help_text="Base64 encoded face image (for face mode)")
    location = serializers.CharField(required=False, allow_blank=True, help_text="Location where attendance is marked")
    notes = serializers.CharField(required=False, allow_blank=True, help_text="Additional notes")
    
    def validate(self, data):
        """
        Ensure at least one identifier is provided (QR or face)
        """
        if not any([data.get('registration_id'), data.get('token'), data.get('qr_data'), data.get('face_image')]):
            raise serializers.ValidationError(
                "At least one of 'registration_id', 'token', 'qr_data', or 'face_image' must be provided."
            )
        return data


class EditCertificateSerializer(serializers.Serializer):
    """
    Serializer for editing certificate information
    """
    name = serializers.CharField(required=False, max_length=100, help_text="Update name on certificate")
    email = serializers.EmailField(required=False, help_text="Update email on certificate")
    phone = serializers.CharField(required=False, max_length=20, help_text="Update phone on certificate")
    attended_date = serializers.DateField(required=False, help_text="Update attended date (YYYY-MM-DD format). Updates the first attendance record if attendance_id not provided.")
    attendance_id = serializers.IntegerField(required=False, help_text="Optional: Specific attendance record ID to update. If not provided, updates the first attendance record.")
    
    def validate_email(self, value):
        """
        Validate email uniqueness, but allow if it's the same registration
        """
        return value


class CollegeSerializer(serializers.ModelSerializer):
    """
    Serializer for College model
    """
    class Meta:
        model = College
        fields = ['id', 'collagename', 'username', 'password', 'phone', 'email', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'password': {'write_only': True}  # Don't return password in responses
        }
    
    def validate_email(self, value):
        """Validate email uniqueness"""
        if self.instance:  # Update operation
            if College.objects.filter(email=value).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("Email already registered to another college.")
        else:  # Create operation
            if College.objects.filter(email=value).exists():
                raise serializers.ValidationError("Email already registered.")
        return value
    
    def validate_username(self, value):
        """Validate username uniqueness"""
        if self.instance:  # Update operation
            if College.objects.filter(username=value).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("Username already taken.")
        else:  # Create operation
            if College.objects.filter(username=value).exists():
                raise serializers.ValidationError("Username already taken.")
        return value
    
    def create(self, validated_data):
        """Create college with hashed password"""
        password = validated_data.pop('password', None)
        college = College(**validated_data)
        if password:
            college.password = password  # Will be hashed in save() method
        college.save()
        return college
    
    def update(self, instance, validated_data):
        """Update college, handling password hashing"""
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.password = password  # Will be hashed in save() method
        instance.save()
        return instance


class CollegeResponseSerializer(serializers.ModelSerializer):
    """
    Serializer for College responses (without password)
    """
    class Meta:
        model = College
        fields = ['id', 'collagename', 'username', 'phone', 'email', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CollegeLoginSerializer(serializers.Serializer):
    """
    Serializer for college login
    """
    username = serializers.CharField(required=True, help_text="College username")
    password = serializers.CharField(required=True, write_only=True, help_text="College password")
    
    def validate(self, data):
        """
        Validate username and password
        """
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            raise serializers.ValidationError("Username and password are required.")
        
        try:
            college = College.objects.get(username=username)
        except College.DoesNotExist:
            raise serializers.ValidationError("Invalid username or password.")
        
        # Check password
        if not college.check_password(password):
            raise serializers.ValidationError("Invalid username or password.")
        
        # Store college in validated_data for use in view
        data['college'] = college
        return data


class ProgramSerializer(serializers.ModelSerializer):
    """
    Serializer for Program model (input/output)
    """

    class Meta:
        model = Program
        fields = ['id', 'collageday', 'arts_day', 'english_day', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProgramResponseSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for Program responses
    """

    class Meta:
        model = Program
        fields = ['id', 'collageday', 'arts_day', 'english_day', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CampaignSerializer(serializers.ModelSerializer):
    """
    Serializer for Campaign model
    """
    class Meta:
        model = Campaign
        fields = ['id', 'name', 'registration_start', 'registration_end', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate(self, data):
        """
        Validate that registration_start is before registration_end
        """
        registration_start = data.get('registration_start')
        registration_end = data.get('registration_end')
        
        # For updates, get existing values if not provided
        if self.instance:
            registration_start = registration_start if registration_start else self.instance.registration_start
            registration_end = registration_end if registration_end else self.instance.registration_end
        
        if registration_start and registration_end:
            if registration_start >= registration_end:
                raise serializers.ValidationError(
                    "Registration start date must be before registration end date."
                )
        
        return data


class CampaignResponseSerializer(serializers.ModelSerializer):
    """
    Serializer for Campaign responses with status information
    """
    registration_status = serializers.SerializerMethodField()
    is_registration_open = serializers.SerializerMethodField()
    is_registration_closed = serializers.SerializerMethodField()
    
    class Meta:
        model = Campaign
        fields = ['id', 'name', 'registration_start', 'registration_end', 
                  'registration_status', 'is_registration_open', 'is_registration_closed',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at', 'registration_status', 
                          'is_registration_open', 'is_registration_closed']
    
    def get_registration_status(self, obj):
        """Get human-readable registration status"""
        if obj.is_registration_open():
            return "Open"
        elif obj.is_registration_closed():
            return "Closed"
        else:
            return "Not Started"
    
    def get_is_registration_open(self, obj):
        """Check if registration is currently open"""
        return obj.is_registration_open()
    
    def get_is_registration_closed(self, obj):
        """Check if registration is closed"""
        return obj.is_registration_closed()


class ModeSettingsSerializer(serializers.ModelSerializer):
    """
    Serializer for SystemSettings (QR vs Face modes).
    """

    class Meta:
        model = SystemSettings
        fields = ['registration_mode', 'attendance_mode', 'updated_at']
        read_only_fields = ['updated_at']


class ProgramReviewSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and viewing program reviews.
    """

    class Meta:
        model = ProgramReview
        fields = [
            'id',
            'q1_overall_quality',
            'q2_content_quality',
            'q3_pace_appropriateness',
            'q4_trainer_clarity',
            'q5_trainer_engagement',
            'q6_materials_usefulness',
            'q7_confidence_apply',
            'suggestions',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def validate(self, data):
        """
        Ensure all rating fields are provided and between 1 and 5.
        """
        rating_fields = [
            'q1_overall_quality',
            'q2_content_quality',
            'q3_pace_appropriateness',
            'q4_trainer_clarity',
            'q5_trainer_engagement',
            'q6_materials_usefulness',
            'q7_confidence_apply',
        ]
        errors = {}
        for field in rating_fields:
            value = data.get(field)
            if value is None:
                errors[field] = ['This field is required.']
            else:
                try:
                    ivalue = int(value)
                except (TypeError, ValueError):
                    errors[field] = ['Rating must be an integer between 1 and 5.']
                    continue
                if not (1 <= ivalue <= 5):
                    errors[field] = ['Rating must be between 1 and 5.']
        if errors:
            raise serializers.ValidationError(errors)
        return data
