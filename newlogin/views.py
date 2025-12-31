from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.shortcuts import render, get_object_or_404
from django.core.mail import send_mail, EmailMessage
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from django.template.loader import render_to_string
from django.http import HttpResponse
from xhtml2pdf import pisa
import qrcode
from io import BytesIO
from django.core.files.base import ContentFile
import uuid
import logging

from .models import Registration, Attendance, College, Program, Campaign, ProgramReview, SystemSettings
from .serializers import (InitialRegistrationSerializer, CompleteRegistrationSerializer, 
                         RegistrationResponseSerializer, AttendanceSerializer, AttendanceMarkSerializer,
                         EditCertificateSerializer, CollegeSerializer, CollegeResponseSerializer,
                         CollegeLoginSerializer, ProgramSerializer, ProgramResponseSerializer,
                         CampaignSerializer, CampaignResponseSerializer, ProgramReviewSerializer,
                         ModeSettingsSerializer)
from .mediapipe_face_utils import (
    extract_face_embedding_from_base64,
    find_registration_by_face,
    is_face_detected,
    MEDIAPIPE_AVAILABLE
)
import json

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([AllowAny])
def initial_registration(request):
    """
    Initial registration endpoint.
    Accepts: name, email, phone, campaign_id (optional)
    Returns: token
    Sends: Email with registration link
    """
    # Check if registration is open for the campaign
    campaign_id = request.data.get('campaign_id')
    campaign = None
    
    if campaign_id:
        try:
            campaign = Campaign.objects.get(id=campaign_id)
        except Campaign.DoesNotExist:
            return Response(
                {'error': 'Campaign not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    else:
        # Get the most recent active campaign (registration is open)
        now = timezone.now()
        campaign = Campaign.objects.filter(
            registration_start__lte=now,
            registration_end__gte=now
        ).order_by('-created_at').first()
        
        # If no active campaign, check if any campaign's registration has closed
        if not campaign:
            closed_campaign = Campaign.objects.filter(
                registration_end__lt=now
            ).order_by('-registration_end').first()
            if closed_campaign:
                return Response(
                    {
                        'error': 'Registration Closed',
                        'message': f'Registration for "{closed_campaign.name}" closed on {closed_campaign.registration_end.strftime("%Y-%m-%d %H:%M:%S")}',
                        'campaign_name': closed_campaign.name,
                        'registration_end': closed_campaign.registration_end.isoformat()
                    },
                    status=status.HTTP_403_FORBIDDEN
                )
    
    # Check if registration is open for the campaign
    if campaign:
        now = timezone.now()
        if now < campaign.registration_start:
            return Response(
                {
                    'error': 'Registration Not Started',
                    'message': f'Registration for "{campaign.name}" will start on {campaign.registration_start.strftime("%Y-%m-%d %H:%M:%S")}',
                    'campaign_name': campaign.name,
                    'registration_start': campaign.registration_start.isoformat()
                },
                status=status.HTTP_403_FORBIDDEN
            )
        elif now > campaign.registration_end:
            return Response(
                {
                    'error': 'Registration Closed',
                    'message': f'Registration for "{campaign.name}" closed on {campaign.registration_end.strftime("%Y-%m-%d %H:%M:%S")}',
                    'campaign_name': campaign.name,
                    'registration_end': campaign.registration_end.isoformat()
                },
                status=status.HTTP_403_FORBIDDEN
            )
    
    # Check registration mode
    settings_obj = SystemSettings.get_solo()
    registration_mode = settings_obj.registration_mode
    
    serializer = InitialRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        # Get face_image before save() removes it from validated_data
        face_image = serializer.validated_data.get('face_image')
        face_recognition_enabled = False
        
        registration = serializer.save()
        if campaign:
            registration.campaign = campaign
        
        # Handle face recognition mode
        
        if registration_mode == 'face':
            # Face mode: require face_image, complete registration immediately
            if not face_image:
                return Response(
                    {'error': 'Face image is required for face recognition mode'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if not MEDIAPIPE_AVAILABLE:
                return Response(
                    {
                        'error': 'Face recognition not available',
                        'message': 'MediaPipe is not installed. Please install it with: pip install mediapipe'
                    },
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            
            # Check if face is detected
            if not is_face_detected(face_image):
                return Response(
                    {'error': 'No face detected in the provided image. Please provide a clear face photo.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Extract and store face embedding
            face_embedding = extract_face_embedding_from_base64(face_image)
            if face_embedding:
                registration.face_image_data = json.dumps(face_embedding)
                face_recognition_enabled = True
                logger.info(f"Face embedding extracted and stored for registration {registration.id}")
            else:
                return Response(
                    {'error': 'Failed to extract face features. Please provide a clearer face photo.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Complete registration immediately in face mode
            registration.status = 'completed'
            registration.completed_at = timezone.now()
            if not registration.registration_id:
                registration.registration_id = f"REG-{registration.id:06d}"
            
            # Generate QR code
            qr_data = f"Registration ID: {registration.registration_id}\nName: {registration.name}\nEmail: {registration.email}\nPhone: {registration.phone}"
            if registration.place:
                qr_data += f"\nPlace: {registration.place}"
            if registration.college:
                qr_data += f"\nCollege: {registration.college}"
            if registration.department:
                qr_data += f"\nDepartment: {registration.department}"
            
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(qr_data)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            
            registration.qr_code.save(
                f'qr_{registration.id}.png',
                ContentFile(buffer.read()),
                save=True
            )
            
            registration.save()
            
            # Return ID card URL directly (no email sent in face mode)
            id_card_url = request.build_absolute_uri(
                reverse('newlogin:id_card', kwargs={'token': registration.token})
            )
            
            response_serializer = RegistrationResponseSerializer(registration)
            return Response({
                'message': 'Registration completed successfully with face recognition!',
                'id_card_url': id_card_url,
                'registration_id': registration.registration_id,
                'face_recognition_enabled': face_recognition_enabled,
                'registration': response_serializer.data
            }, status=status.HTTP_201_CREATED)
        
        # QR mode: send email with registration link
        # Also store face data if provided (for future face recognition attendance)
        if face_image and MEDIAPIPE_AVAILABLE:
            # Check if face is detected
            if is_face_detected(face_image):
                # Extract and store face embedding for future attendance
                face_embedding = extract_face_embedding_from_base64(face_image)
                if face_embedding:
                    registration.face_image_data = json.dumps(face_embedding)
                    logger.info(f"Face embedding extracted and stored for QR mode registration {registration.id}")
        
        registration.status = 'email_sent'
        registration.save()
        
        # Generate registration URL - ensure it works on mobile data
        # Priority: EMAIL_BASE_URL (for ngrok/mobile data) > request.build_absolute_uri()
        base_url = getattr(settings, 'EMAIL_BASE_URL', None)
        
        if base_url:
            # Use configured base URL (ngrok, public IP, or domain)
            # Remove trailing slash if present
            base_url = base_url.rstrip('/')
            registration_url = f"{base_url}/complete-registration/{registration.token}/"
            logger.info(f"Using EMAIL_BASE_URL for registration link: {registration_url}")
        else:
            # Fallback to request-based URL (works for same network)
            registration_url = request.build_absolute_uri(
                reverse('newlogin:complete_registration_form', kwargs={'token': registration.token})
            )
            logger.info(f"Using request.build_absolute_uri() for registration link: {registration_url}")
            logger.warning("EMAIL_BASE_URL not set - links may not work on mobile data. Consider using ngrok.")
        
        logger.info(f"Registration URL generated: {registration_url}")
        logger.info(f"Sending email to: {registration.email}")
        
        # Send email with HTML template
        try:
            # Create HTML email content
            html_message = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                    .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                    .button {{ display: inline-block; padding: 15px 30px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                    .button:hover {{ background: #764ba2; }}
                    .footer {{ text-align: center; margin-top: 20px; color: #666; font-size: 12px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Complete Your Registration</h1>
                    </div>
                    <div class="content">
                        <p>Hello {registration.name},</p>
                        <p>Thank you for starting your registration. Please complete your registration by clicking the button below:</p>
                        <div style="text-align: center;">
                            <a href="{registration_url}" class="button">Complete Registration</a>
                        </div>
                        <p>Or copy and paste this link into your browser:</p>
                        <p style="word-break: break-all; color: #667eea;">{registration_url}</p>
                        <p><strong>Your Registration Token:</strong> {registration.token}</p>
                        <p>If you did not request this registration, please ignore this email.</p>
                    </div>
                    <div class="footer">
                        <p>This is an automated message. Please do not reply to this email.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Plain text version
            plain_message = f"""
            Complete Your Registration
            
            Hello {registration.name},
            
            Thank you for starting your registration. Please complete your registration by visiting the following link:
            
            {registration_url}
            
            Your Registration Token: {registration.token}
            
            If you did not request this registration, please ignore this email.
            """
            
            # Send email with proper authentication
            # Verify email settings before sending
            if not settings.EMAIL_HOST_PASSWORD:
                raise ValueError("EMAIL_HOST_PASSWORD is not set in settings.py")
            
            if len(settings.EMAIL_HOST_PASSWORD) < 16:
                logger.warning(f"Email password length is {len(settings.EMAIL_HOST_PASSWORD)}, Gmail App Passwords should be 16 characters")
            
            try:
                # Use send_mail which handles connection and authentication automatically
                from django.core.mail import send_mail
                
                # Send email with HTML content
                send_mail(
                    subject='Complete Your Registration',
                    message=plain_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[registration.email],
                    html_message=html_message,
                    fail_silently=False,
                )
                
                logger.info(f"Registration email sent successfully to {registration.email}")
                print(f"✓ Email sent successfully to {registration.email}")
                print(f"  Registration URL: {registration_url}")
                
            except Exception as send_error:
                # Log detailed error for debugging
                error_type = type(send_error).__name__
                error_msg = str(send_error)
                
                # Check if it's an authentication error
                if 'Authentication' in error_msg or '530' in error_msg or '535' in error_msg:
                    logger.error(f"SMTP Authentication failed. Please verify:")
                    logger.error(f"  1. EMAIL_HOST_PASSWORD is correct (16 characters, no spaces)")
                    logger.error(f"  2. 2-Step Verification is enabled on Google account")
                    logger.error(f"  3. App Password was generated correctly")
                    print("=" * 60)
                    print("SMTP AUTHENTICATION ERROR:")
                    print("  The Gmail App Password appears to be incorrect or expired.")
                    print("  Current password length: " + str(len(settings.EMAIL_HOST_PASSWORD)))
                    print("  Please:")
                    print("  1. Go to: https://myaccount.google.com/apppasswords")
                    print("  2. Generate a NEW App Password (16 characters)")
                    print("  3. Update EMAIL_HOST_PASSWORD in settings.py (remove all spaces)")
                    print("=" * 60)
                
                # Re-raise the error so it's caught by outer exception handler
                raise send_error
            
        except Exception as e:
            # Log detailed error for debugging
            error_type = type(e).__name__
            error_details = str(e)
            error_msg = f"Email sending failed to {registration.email}: {error_type} - {error_details}"
            logger.error(error_msg, exc_info=True)
            print("=" * 60)
            print("EMAIL SENDING ERROR:")
            print(f"  To: {registration.email}")
            print(f"  Error Type: {error_type}")
            print(f"  Error Details: {error_details}")
            print(f"  Registration URL: {registration_url}")
            print("=" * 60)
            email_sent = False
            email_error = f"{error_type}: {error_details}"
        else:
            email_sent = True
            email_error = None
        
        # Return token in response
        response_serializer = RegistrationResponseSerializer(registration)
        response_data = {
            'message': 'Registration initiated successfully. Please check your email to complete registration.' if email_sent else 'Registration initiated successfully. However, there was an issue sending the email. Please contact support.',
            'token': registration.token,
            'registration': response_serializer.data
        }
        if not email_sent:
            response_data['email_error'] = email_error
            response_data['registration_url'] = registration_url  # Include URL in response if email failed
        
        return Response(response_data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


def complete_registration_form(request, token):
    """
    Display the complete registration form when user clicks email link
    """
    registration = get_object_or_404(Registration, token=token)
    
    if registration.status == 'completed':
        # Redirect to ID card if already completed
        return render(request, 'registration/already_completed.html', {
            'registration': registration
        })
    
    # Check registration deadline
    campaign = registration.campaign
    current_time = timezone.now()
    registration_closed = False
    registration_message = None
    
    if campaign:
        if current_time > campaign.registration_end:
            registration_closed = True
            registration_message = f'Registration for "{campaign.name}" closed on {campaign.registration_end.strftime("%Y-%m-%d %H:%M:%S")}'
        elif current_time < campaign.registration_start:
            registration_closed = True
            registration_message = f'Registration for "{campaign.name}" will start on {campaign.registration_start.strftime("%Y-%m-%d %H:%M:%S")}'
    
    return render(request, 'registration/complete_registration.html', {
        'token': token,
        'registration': registration,
        'campaign': campaign,
        'current_time': current_time,
        'registration_closed': registration_closed,
        'registration_message': registration_message
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def complete_registration(request, token):
    """
    Complete registration endpoint.
    Accepts: address, date_of_birth, gender, occupation, emergency_contact, emergency_phone
    Generates: QR code
    Returns: Success message with ID card URL
    """
    registration = get_object_or_404(Registration, token=token)
    
    # Backend validation: Check if registration is closed
    campaign = registration.campaign
    current_time = timezone.now()
    
    if campaign:
        if current_time > campaign.registration_end:
            return Response(
                {
                    'error': 'Registration Closed',
                    'message': f'Registration for "{campaign.name}" closed on {campaign.registration_end.strftime("%Y-%m-%d %H:%M:%S")}. Registration is no longer accepted.',
                    'campaign_name': campaign.name,
                    'registration_end': campaign.registration_end.isoformat(),
                    'current_time': current_time.isoformat()
                },
                status=status.HTTP_403_FORBIDDEN
            )
        elif current_time < campaign.registration_start:
            return Response(
                {
                    'error': 'Registration Not Started',
                    'message': f'Registration for "{campaign.name}" will start on {campaign.registration_start.strftime("%Y-%m-%d %H:%M:%S")}',
                    'campaign_name': campaign.name,
                    'registration_start': campaign.registration_start.isoformat(),
                    'current_time': current_time.isoformat()
                },
                status=status.HTTP_403_FORBIDDEN
            )
    
    if registration.status == 'completed':
        return Response({
            'message': 'Registration already completed',
            'id_card_url': request.build_absolute_uri(
                reverse('newlogin:id_card', kwargs={'token': registration.token})
            )
        }, status=status.HTTP_200_OK)
    
    serializer = CompleteRegistrationSerializer(registration, data=request.data, partial=True)
    if serializer.is_valid():
        # Get face_image before save() removes it from validated_data
        face_image = serializer.validated_data.get('face_image')
        face_recognition_enabled = False
        
        serializer.save()
        
        if face_image:
            if not MEDIAPIPE_AVAILABLE:
                logger.warning("MediaPipe not available, face image provided but cannot be processed")
            else:
                # Check if face is detected
                if is_face_detected(face_image):
                    # Extract and store face embedding
                    face_embedding = extract_face_embedding_from_base64(face_image)
                    if face_embedding:
                        registration.face_image_data = json.dumps(face_embedding)
                        face_recognition_enabled = True
                        logger.info(f"Face embedding extracted and stored for registration {registration.id}")
                    else:
                        logger.warning("Failed to extract face embedding from provided image")
                else:
                    logger.warning("No face detected in provided image")
        
        # Update registration status and generate registration ID
        registration.status = 'completed'
        registration.completed_at = timezone.now()
        if not registration.registration_id:
            registration.registration_id = f"REG-{registration.id:06d}"
        registration.save()
        
        # Generate QR code with registration ID and all details
        qr_data = f"Registration ID: {registration.registration_id}\nName: {registration.name}\nEmail: {registration.email}\nPhone: {registration.phone}"
        if registration.place:
            qr_data += f"\nPlace: {registration.place}"
        if registration.college:
            qr_data += f"\nCollege: {registration.college}"
        if registration.department:
            qr_data += f"\nDepartment: {registration.department}"
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save QR code to model
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        registration.qr_code.save(
            f'qr_{registration.id}.png',
            ContentFile(buffer.read()),
            save=True
        )
        
        id_card_url = request.build_absolute_uri(
            reverse('newlogin:id_card', kwargs={'token': registration.token})
        )
        
        response_data = {
            'message': 'Registration completed successfully!',
            'id_card_url': id_card_url,
            'registration_id': registration.registration_id
        }
        
        if face_image:
            response_data['face_recognition_enabled'] = face_recognition_enabled
            if not face_recognition_enabled:
                response_data['warning'] = 'Face image provided but face recognition could not be enabled. Registration completed successfully.'
        
        return Response(response_data, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([AllowAny])
def mode_settings(request):
    """
    Get or update global QR/Face mode settings.

    GET  /api/mode-settings/      -> returns current modes
    PUT  /api/mode-settings/      -> update both registration_mode and attendance_mode
    PATCH /api/mode-settings/     -> partial update

    Allowed values: "qr", "face"
    """
    settings_obj = SystemSettings.get_solo()

    if request.method == 'GET':
        serializer = ModeSettingsSerializer(settings_obj)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # PUT/PATCH
    partial = request.method == 'PATCH'
    serializer = ModeSettingsSerializer(settings_obj, data=request.data, partial=partial)
    if serializer.is_valid():
        serializer.save()
        return Response(
            {
                'message': 'Modes updated successfully',
                **serializer.data,
            },
            status=status.HTTP_200_OK
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


def id_card(request, token):
    """
    Display ID card with QR code
    """
    registration = get_object_or_404(Registration, token=token)
    
    if registration.status != 'completed':
        return render(request, 'registration/registration_incomplete.html', {
            'registration': registration
        })
    
    return render(request, 'registration/id_card.html', {
        'registration': registration
    })


def download_id_card(request, token):
    """
    Download ID card as PDF
    """
    import base64
    
    registration = get_object_or_404(Registration, token=token)
    
    if registration.status != 'completed':
        return render(request, 'registration/registration_incomplete.html', {
            'registration': registration
        })
    
    # Convert QR code image to base64 for embedding in PDF
    qr_code_base64 = None
    if registration.qr_code:
        try:
            # Method 1: Read from file path (most reliable)
            if registration.qr_code.path:
                with open(registration.qr_code.path, 'rb') as img_file:
                    img_data = img_file.read()
                    qr_code_base64 = base64.b64encode(img_data).decode('utf-8')
                    logger.info("QR code image loaded from file path")
        except Exception as e1:
            logger.warning(f"Could not read QR code from path: {e1}")
            try:
                # Method 2: Read from file object
                registration.qr_code.open('rb')
                img_data = registration.qr_code.read()
                registration.qr_code.close()
                qr_code_base64 = base64.b64encode(img_data).decode('utf-8')
                logger.info("QR code image loaded from file object")
            except Exception as e2:
                logger.warning(f"Could not read QR code from file object: {e2}")
                # Method 3: Use absolute URL as fallback
                try:
                    qr_code_url = request.build_absolute_uri(registration.qr_code.url)
                    qr_code_base64 = qr_code_url
                    logger.info("Using QR code URL as fallback")
                except Exception as e3:
                    logger.error(f"Could not get QR code URL: {e3}")
    
    # Render HTML template
    html = render_to_string('registration/id_card_pdf.html', {
        'registration': registration,
        'qr_code_base64': qr_code_base64
    })
    
    # Create PDF
    response = HttpResponse(content_type='application/pdf')
    filename = f'ID_Card_{registration.registration_id or registration.id}.pdf'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Generate PDF
    try:
        pisa_status = pisa.CreatePDF(
            html, 
            dest=response,
            link_callback=None
        )
        if pisa_status.err:
            logger.error(f"PDF generation error: {pisa_status.err}")
            return HttpResponse('Error generating PDF. Please try again.', status=500)
        return response
    except Exception as e:
        logger.error(f"Error generating PDF: {e}")
        return HttpResponse(f'Error generating PDF: {str(e)}', status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_registration_status(request, token):
    """
    Get registration status by token
    """
    try:
        registration = Registration.objects.get(token=token)
        serializer = RegistrationResponseSerializer(registration)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Registration.DoesNotExist:
        return Response(
            {'error': 'Registration not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_registration(request, token):
    """
    Delete registration by token
    """
    try:
        registration = Registration.objects.get(token=token)
        
        # Store registration info for response
        registration_data = {
            'id': registration.id,
            'name': registration.name,
            'email': registration.email,
            'status': registration.status,
            'registration_id': registration.registration_id
        }
        
        # Delete the registration
        registration.delete()
        
        return Response({
            'message': 'Registration deleted successfully',
            'deleted_registration': registration_data
        }, status=status.HTTP_200_OK)
        
    except Registration.DoesNotExist:
        return Response(
            {'error': 'Registration not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error deleting registration: {str(e)}")
        return Response(
            {'error': 'Failed to delete registration', 'details': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['DELETE', 'POST'])
@permission_classes([AllowAny])
def delete_face_recognition(request):
    """
    Delete face recognition registration.
    Accepts: token, registration_id, or face_image (base64) to identify the registration.
    Only deletes registrations that have face recognition data (face_image_data).
    """
    try:
        data = request.data if hasattr(request, 'data') else {}
        token = data.get('token')
        registration_id = data.get('registration_id')
        face_image = data.get('face_image')
        
        registration = None
        
        # Find registration by token
        if token:
            try:
                registration = Registration.objects.get(token=token)
            except Registration.DoesNotExist:
                return Response(
                    {'error': 'Registration not found with the provided token'}, 
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # Find registration by registration_id
        elif registration_id:
            try:
                registration = Registration.objects.get(registration_id=registration_id)
            except Registration.DoesNotExist:
                return Response(
                    {'error': 'Registration not found with the provided registration_id'}, 
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # Find registration by face_image
        elif face_image:
            if not MEDIAPIPE_AVAILABLE:
                return Response(
                    {
                        'error': 'Face recognition not available',
                        'message': 'MediaPipe is not installed. Please install it with: pip install mediapipe'
                    },
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            
            if not is_face_detected(face_image):
                return Response(
                    {'error': 'No face detected in the provided image. Please provide a clear face photo.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get all completed registrations with face data
            registrations = Registration.objects.filter(
                status='completed',
                face_image_data__isnull=False
            ).exclude(face_image_data='')
            
            registration = find_registration_by_face(face_image, registrations)
            
            if not registration:
                return Response(
                    {
                        'error': 'Face not recognized',
                        'message': 'No matching registration found for the provided face image.'
                    },
                    status=status.HTTP_404_NOT_FOUND
                )
        
        else:
            return Response(
                {
                    'error': 'Missing identifier',
                    'message': 'Please provide one of: token, registration_id, or face_image'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verify that registration has face recognition data
        if not registration.face_image_data or registration.face_image_data.strip() == '':
            return Response(
                {
                    'error': 'No face recognition data',
                    'message': 'This registration does not have face recognition data. Use the regular delete-registration endpoint instead.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Store registration info for response
        registration_data = {
            'id': registration.id,
            'name': registration.name,
            'email': registration.email,
            'status': registration.status,
            'registration_id': registration.registration_id,
            'has_face_data': True
        }
        
        # Delete the registration (this will also delete face_image_data)
        registration.delete()
        
        return Response({
            'message': 'Face recognition registration deleted successfully',
            'deleted_registration': registration_data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error deleting face recognition registration: {str(e)}")
        return Response(
            {'error': 'Failed to delete face recognition registration', 'details': str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def mark_attendance(request):
    """
    Mark attendance by scanning QR code from ID card or face recognition.
    Accepts: registration_id, token, qr_data (full QR code string), or face_image (base64)
    """
    logger.info(f"Mark attendance API called. Method: {request.method}")
    logger.info(f"Request data: {request.data}")
    logger.info(f"Content-Type: {request.content_type}")
    
    # Check attendance mode
    settings_obj = SystemSettings.get_solo()
    attendance_mode = settings_obj.attendance_mode
    
    serializer = AttendanceMarkSerializer(data=request.data)
    
    if not serializer.is_valid():
        logger.error(f"Serializer validation failed: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    registration = None
    
    try:
        # Handle face recognition mode
        if attendance_mode == 'face':
            face_image = data.get('face_image')
            
            if not face_image:
                return Response(
                    {'error': 'Face image is required for face recognition mode'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if not MEDIAPIPE_AVAILABLE:
                return Response(
                    {
                        'error': 'Face recognition not available',
                        'message': 'MediaPipe is not installed. Please install it with: pip install mediapipe'
                    },
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            
            # Check if face is detected
            if not is_face_detected(face_image):
                return Response(
                    {'error': 'No face detected in the provided image. Please provide a clear face photo.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Find registration by face match
            # Get all completed registrations with face data
            registrations = Registration.objects.filter(
                status='completed',
                face_image_data__isnull=False
            ).exclude(face_image_data='')
            
            registration_count = registrations.count()
            logger.info(f"Found {registration_count} completed registrations with face data")
            
            if registration_count == 0:
                return Response(
                    {
                        'error': 'No registrations with face data',
                        'message': 'No completed registrations found with face recognition data. Please ensure users have registered with face recognition enabled.'
                    },
                    status=status.HTTP_404_NOT_FOUND
                )
            
            registration = find_registration_by_face(face_image, registrations)
            
            if not registration:
                logger.warning(f"Face recognition failed: No matching registration found among {registration_count} registrations")
                return Response(
                    {
                        'error': 'Face not recognized',
                        'message': 'No matching registration found for the provided face image. Please ensure you are using the same face that was registered.',
                        'debug_info': {
                            'total_registrations_checked': registration_count
                        }
                    },
                    status=status.HTTP_404_NOT_FOUND
                )
            
            logger.info(f"✓ Face match found: {registration.registration_id} - {registration.name}")
            logger.info(f"Registration object: {registration}, ID: {registration.id}, Status: {registration.status}")
        
        # Handle QR code mode (existing logic)
        else:
            # Method 1: Parse QR data string
            if data.get('qr_data'):
                qr_data = data['qr_data']
                logger.info(f"Received QR data: {qr_data[:200]}...")  # Log for debugging
                
                # QR code format: "Registration ID: REG-XXXXXX\nName: ...\nEmail: ...\nPhone: ..."
                # Extract all possible identifiers
                if 'Registration ID:' in qr_data or 'Email:' in qr_data:
                    lines = qr_data.split('\n')
                    reg_id = None
                    email = None
                    name = None
                    phone = None
                    
                    for line in lines:
                        if 'Registration ID:' in line:
                            reg_id = line.split('Registration ID:')[1].strip()
                        elif 'Email:' in line:
                            email = line.split('Email:')[1].strip()
                        elif 'Name:' in line:
                            name = line.split('Name:')[1].strip()
                        elif 'Phone:' in line:
                            phone = line.split('Phone:')[1].strip()
                    
                    # Try to find by registration_id first
                    if reg_id:
                        registration = Registration.objects.filter(registration_id=reg_id).first()
                        logger.info(f"Tried to find by registration_id '{reg_id}': {'Found' if registration else 'Not found'}")
                        
                        # If not found, try to extract numeric ID from REG-XXXXXX format
                        if not registration and reg_id.startswith('REG-'):
                            try:
                                # Extract number from REG-000019 format
                                numeric_id = int(reg_id.replace('REG-', '').lstrip('0') or '0')
                                if numeric_id > 0:
                                    registration = Registration.objects.filter(id=numeric_id).first()
                                    logger.info(f"Tried to find by numeric ID {numeric_id}: {'Found' if registration else 'Not found'}")
                            except (ValueError, AttributeError) as e:
                                logger.warning(f"Error extracting numeric ID from '{reg_id}': {e}")
                    
                    # If still not found, try by email
                    if not registration and email:
                        registration = Registration.objects.filter(email=email).first()
                        logger.info(f"Tried to find by email '{email}': {'Found' if registration else 'Not found'}")
                    
                    # If still not found, try by name and phone combination
                    if not registration and name and phone:
                        registration = Registration.objects.filter(name=name, phone=phone).first()
                        logger.info(f"Tried to find by name '{name}' and phone '{phone}': {'Found' if registration else 'Not found'}")
        
            # Method 2: Use registration_id directly
            if not registration and data.get('registration_id'):
                reg_id = data['registration_id']
                registration = Registration.objects.filter(registration_id=reg_id).first()
                
                # If not found, try to extract numeric ID from REG-XXXXXX format
                if not registration and reg_id.startswith('REG-'):
                    try:
                        numeric_id = int(reg_id.replace('REG-', '').lstrip('0') or '0')
                        if numeric_id > 0:
                            registration = Registration.objects.filter(id=numeric_id).first()
                    except (ValueError, AttributeError):
                        pass
            
            # Method 3: Use token
            if not registration and data.get('token'):
                registration = Registration.objects.filter(token=data['token']).first()
        
        if not registration:
            logger.error(f"Registration not found. QR data: {data.get('qr_data', 'N/A')[:200]}")
            return Response(
                {
                    'error': 'Registration not found. Please check the QR code data.',
                    'debug_info': {
                        'received_qr_data': data.get('qr_data', '')[:200] if data.get('qr_data') else None,
                        'received_registration_id': data.get('registration_id'),
                        'received_token': data.get('token')[:20] + '...' if data.get('token') else None
                    }
                },
                status=status.HTTP_404_NOT_FOUND
            )
        
        if registration.status != 'completed':
            logger.warning(f"Registration {registration.registration_id} status is '{registration.status}', not 'completed'")
            return Response(
                {'error': 'Registration is not completed. Cannot mark attendance.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if attendance already marked today
        # Use timezone-aware date to ensure consistency
        today = timezone.now().date()
        logger.info(f"Checking for existing attendance for {registration.name} (ID: {registration.registration_id}) on {today}")
        
        existing_attendance = Attendance.objects.filter(
            registration=registration,
            date=today
        ).first()
        
        if existing_attendance:
            # Return existing attendance info
            attendance_serializer = AttendanceSerializer(existing_attendance)
            logger.info(f"Attendance already marked for {registration.name} (ID: {registration.registration_id})")
            return Response({
                'success': True,
                'message': 'Attendance already marked for today',
                'attendance': attendance_serializer.data,
                'already_marked': True,
                'registration': {
                    'name': registration.name,
                    'email': registration.email,
                    'registration_id': registration.registration_id
                }
            }, status=status.HTTP_200_OK)
        
        # Create new attendance record with explicit date
        try:
            logger.info(f"Attempting to create attendance for registration {registration.id} ({registration.registration_id}) on date {today}")
            attendance = Attendance.objects.create(
                registration=registration,
                date=today,  # Explicitly set date to avoid timezone issues
                location=data.get('location', ''),
                notes=data.get('notes', '')
            )
            logger.info(f"✓ Successfully created attendance record: ID {attendance.id} for {registration.name} (Registration ID: {registration.registration_id}) on {today}")
        except Exception as create_error:
            logger.error(f"✗ Error creating attendance: {str(create_error)}", exc_info=True)
            import traceback
            logger.error(f"Full traceback: {traceback.format_exc()}")
            # Check if it's a unique constraint error (attendance was created between check and create)
            existing_attendance = Attendance.objects.filter(
                registration=registration,
                date=today
            ).first()
            if existing_attendance:
                logger.info(f"Found existing attendance record (ID: {existing_attendance.id}) that was created between check and create")
                attendance_serializer = AttendanceSerializer(existing_attendance)
                return Response({
                    'success': True,
                    'message': 'Attendance already marked for today',
                    'attendance': attendance_serializer.data,
                    'already_marked': True,
                    'registration': {
                        'name': registration.name,
                        'email': registration.email,
                        'registration_id': registration.registration_id
                    }
                }, status=status.HTTP_200_OK)
            else:
                logger.error(f"No existing attendance found, re-raising error: {create_error}")
                raise create_error
        
        attendance_serializer = AttendanceSerializer(attendance)
        
        logger.info(f"Attendance marked successfully for {registration.name} (ID: {registration.registration_id})")
        
        return Response({
            'success': True,
            'message': 'Attendance marked successfully',
            'attendance': attendance_serializer.data,
            'already_marked': False,
            'registration': {
                'name': registration.name,
                'email': registration.email,
                'registration_id': registration.registration_id
            }
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        import traceback
        error_traceback = traceback.format_exc()
        logger.error(f"✗ Error marking attendance: {str(e)}")
        logger.error(f"Full traceback:\n{error_traceback}")
        return Response(
            {
                'error': 'Failed to mark attendance',
                'details': str(e),
                'traceback': error_traceback if settings.DEBUG else None
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def get_attendance_list(request, registration_id=None):
    """
    Get attendance records for a registration or all attendances
    """
    if registration_id:
        try:
            registration = Registration.objects.get(registration_id=registration_id)
            attendances = Attendance.objects.filter(registration=registration)
            serializer = AttendanceSerializer(attendances, many=True)
            return Response({
                'registration': {
                    'id': registration.id,
                    'name': registration.name,
                    'registration_id': registration.registration_id,
                    'email': registration.email
                },
                'total_attendances': attendances.count(),
                'attendances': serializer.data
            }, status=status.HTTP_200_OK)
        except Registration.DoesNotExist:
            return Response(
                {'error': 'Registration not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    else:
        # Get all attendances (with pagination in production)
        attendances = Attendance.objects.all()[:100]  # Limit to 100 for now
        serializer = AttendanceSerializer(attendances, many=True)
        return Response({
            'total_attendances': Attendance.objects.count(),
            'attendances': serializer.data
        }, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_attendance(request, attendance_id=None):
    """
    Delete an attendance record by ID, or by registration_id and date
    """
    try:
        attendance = None
        
        # Method 1: Delete by attendance ID (from URL)
        if attendance_id:
            try:
                attendance = Attendance.objects.get(id=attendance_id)
            except Attendance.DoesNotExist:
                return Response(
                    {'error': 'Attendance record not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # Method 2: Delete by registration_id and date (from request body)
        elif request.data.get('registration_id') and request.data.get('date'):
            registration_id = request.data.get('registration_id')
            date = request.data.get('date')
            
            try:
                registration = Registration.objects.get(registration_id=registration_id)
                attendance = Attendance.objects.get(registration=registration, date=date)
            except Registration.DoesNotExist:
                return Response(
                    {'error': 'Registration not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            except Attendance.DoesNotExist:
                return Response(
                    {'error': 'Attendance record not found for the specified date'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # Method 3: Delete by attendance ID from request body
        elif request.data.get('attendance_id'):
            attendance_id = request.data.get('attendance_id')
            try:
                attendance = Attendance.objects.get(id=attendance_id)
            except Attendance.DoesNotExist:
                return Response(
                    {'error': 'Attendance record not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        else:
            return Response(
                {'error': 'Please provide attendance_id (in URL or body), or registration_id and date in request body'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if attendance:
            # Store attendance info before deletion
            attendance_data = {
                'id': attendance.id,
                'registration_name': attendance.registration.name,
                'registration_id': attendance.registration.registration_id,
                'date': str(attendance.date),
                'marked_at': str(attendance.marked_at),
                'location': attendance.location,
                'notes': attendance.notes
            }
            
            attendance.delete()
            
            logger.info(f"Attendance deleted: {attendance_data['registration_name']} - {attendance_data['date']}")
            
            return Response({
                'message': 'Attendance record deleted successfully',
                'deleted_attendance': attendance_data
            }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error deleting attendance: {str(e)}")
        return Response(
            {'error': 'Failed to delete attendance', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def test_attendance(request):
    """
    Test page for marking attendance
    """
    return render(request, 'registration/test_attendance.html')


def view_attendance(request):
    """
    View all attendance records
    """
    return render(request, 'registration/view_attendance.html')


def qr_scanner(request):
    """
    QR code scanner page with camera support to mark attendance
    """
    return render(request, 'registration/qr_scanner.html')


def certificate(request, token):
    """
    Display certificate for a registration
    """
    registration = get_object_or_404(Registration, token=token)
    # Refresh from database to ensure we have the latest data
    registration.refresh_from_db()
    
    if registration.status != 'completed':
        return render(request, 'registration/registration_incomplete.html', {
            'registration': registration
        })
    
    # Check if user has attendance records
    attendances = Attendance.objects.filter(registration=registration)
    if not attendances.exists():
        return render(request, 'registration/no_attendance.html', {
            'registration': registration
        })
    
    # Get total attendance count
    total_attendances = attendances.count()
    
    return render(request, 'registration/certificate.html', {
        'registration': registration,
        'total_attendances': total_attendances,
        'attendances': attendances,
        'current_date': timezone.now().strftime("%B %d, %Y"),  # Date when certificate page is viewed/sent
    })


def download_certificate(request, token):
    """
    Download certificate as PDF
    """
    import base64
    
    registration = get_object_or_404(Registration, token=token)
    # Refresh from database to ensure we have the latest data
    registration.refresh_from_db()
    
    if registration.status != 'completed':
        return render(request, 'registration/registration_incomplete.html', {
            'registration': registration
        })
    
    # Check if user has attendance records
    attendances = Attendance.objects.filter(registration=registration)
    if not attendances.exists():
        return render(request, 'registration/no_attendance.html', {
            'registration': registration
        })
    
    # Get total attendance count
    total_attendances = attendances.count()
    
    # Render HTML template with current date
    html = render_to_string('registration/certificate_pdf.html', {
        'registration': registration,
        'total_attendances': total_attendances,
        'attendances': attendances,
        'current_date': timezone.now().strftime("%B %d, %Y")  # Format: January 01, 2025
    })
    
    # Create PDF
    response = HttpResponse(content_type='application/pdf')
    filename = f'Certificate_{registration.registration_id or registration.id}.pdf'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Generate PDF
    try:
        pisa_status = pisa.CreatePDF(
            html, 
            dest=response,
            link_callback=None
        )
        if pisa_status.err:
            logger.error(f"PDF generation error: {pisa_status.err}")
            return HttpResponse('Error generating PDF. Please try again.', status=500)
        return response
    except Exception as e:
        logger.error(f"Error generating PDF: {e}")
        return HttpResponse(f'Error generating PDF: {str(e)}', status=500)


@api_view(['POST'])
@permission_classes([AllowAny])
def submit_program_review(request, token):
    """
    Submit a program review when the participant downloads the certificate.

    Accepts 7 rating questions (1–5) and an optional suggestions text.
    Uses the registration token from the certificate link.
    """
    registration = get_object_or_404(Registration, token=token)

    # Ensure registration is completed and has attendance (same rules as certificate)
    if registration.status != 'completed':
        return Response(
            {'error': 'Registration is not completed. Cannot submit review.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    attendances = Attendance.objects.filter(registration=registration)
    if not attendances.exists():
        return Response(
            {'error': 'No attendance records found. Certificate and review are only available after attendance.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Prevent duplicate reviews (one review per registration)
    if hasattr(registration, 'program_review'):
        return Response(
            {'error': 'Review already submitted for this registration.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    serializer = ProgramReviewSerializer(data=request.data)
    if serializer.is_valid():
        review = serializer.save(registration=registration)
        return Response(
            {
                'message': 'Program review submitted successfully.',
                'review_id': review.id
            },
            status=status.HTTP_201_CREATED
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def send_certificates_to_all(request):
    """
    Send certificate emails to all students who have attendance records
    """
    try:
        # Get all unique registrations that have attendance records
        attendances = Attendance.objects.all().select_related('registration')
        unique_registrations = {}
        
        for attendance in attendances:
            reg = attendance.registration
            if reg.id not in unique_registrations:
                unique_registrations[reg.id] = {
                    'registration': reg,
                    'attendances': []
                }
            unique_registrations[reg.id]['attendances'].append(attendance)
        
        if not unique_registrations:
            return Response({
                'message': 'No students with attendance records found',
                'sent_count': 0
            }, status=status.HTTP_200_OK)
        
        # Get base URL for certificate links
        base_url = getattr(settings, 'EMAIL_BASE_URL', None)
        if not base_url:
            base_url = request.build_absolute_uri('/').rstrip('/')
        
        base_url = base_url.rstrip('/')
        
        sent_count = 0
        failed_count = 0
        failed_emails = []
        
        for reg_data in unique_registrations.values():
            registration = reg_data['registration']
            total_attendances = len(reg_data['attendances'])
            
            # Generate certificate URL
            certificate_url = f"{base_url}/certificate/{registration.token}/"
            
            # Create HTML email content
            html_message = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                    .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                    .button {{ display: inline-block; padding: 15px 30px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                    .button:hover {{ background: #764ba2; }}
                    .footer {{ text-align: center; margin-top: 20px; color: #666; font-size: 12px; }}
                    .stats {{ background: white; padding: 20px; border-radius: 5px; margin: 20px 0; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🎓 Your Certificate is Ready!</h1>
                    </div>
                    <div class="content">
                        <p>Hello {registration.name},</p>
                        <p>Congratulations! Your certificate is ready for download.</p>
                        <div class="stats">
                            <p><strong>Total Attendances:</strong> {total_attendances}</p>
                            <p><strong>Registration ID:</strong> {registration.registration_id or 'N/A'}</p>
                        </div>
                        <p>Click the button below to view and download your certificate:</p>
                        <div style="text-align: center;">
                            <a href="{certificate_url}" class="button">View & Download Certificate</a>
                        </div>
                        <p>Or copy and paste this link into your browser:</p>
                        <p style="word-break: break-all; color: #667eea;">{certificate_url}</p>
                        <p>Thank you for your participation!</p>
                    </div>
                    <div class="footer">
                        <p>This is an automated message. Please do not reply to this email.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Plain text version
            plain_message = f"""
            Your Certificate is Ready!
            
            Hello {registration.name},
            
            Congratulations! Your certificate is ready for download.
            
            Total Attendances: {total_attendances}
            Registration ID: {registration.registration_id or 'N/A'}
            
            View and download your certificate by visiting:
            {certificate_url}
            
            Thank you for your participation!
            """
            
            try:
                send_mail(
                    subject='🎓 Your Certificate is Ready!',
                    message=plain_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[registration.email],
                    html_message=html_message,
                    fail_silently=False,
                )
                sent_count += 1
                logger.info(f"Certificate email sent successfully to {registration.email}")
            except Exception as e:
                failed_count += 1
                failed_emails.append({
                    'email': registration.email,
                    'name': registration.name,
                    'error': str(e)
                })
                logger.error(f"Failed to send certificate email to {registration.email}: {str(e)}")
        
        response_data = {
            'message': f'Certificate emails sent to {sent_count} students',
            'sent_count': sent_count,
            'failed_count': failed_count,
            'total_students': len(unique_registrations)
        }
        
        if failed_emails:
            response_data['failed_emails'] = failed_emails
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error sending certificates: {str(e)}")
        return Response(
            {'error': 'Failed to send certificates', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PUT', 'PATCH'])
@permission_classes([AllowAny])
def edit_certificate(request, token):
    """
    Edit certificate information: name, email, phone, and attended date
    """
    try:
        registration = get_object_or_404(Registration, token=token)
        
        serializer = EditCertificateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        updated_fields = []
        
        # Update registration fields if provided
        if 'name' in data:
            old_name = registration.name
            registration.name = data['name']
            updated_fields.append('name')
            logger.info(f"Updating name from '{old_name}' to '{data['name']}' for registration {registration.id}")
        
        if 'email' in data:
            # Check if email is already used by another registration
            existing_reg = Registration.objects.filter(email=data['email']).exclude(id=registration.id).first()
            if existing_reg:
                return Response(
                    {'error': 'Email already registered to another user'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            registration.email = data['email']
            updated_fields.append('email')
        
        if 'phone' in data:
            registration.phone = data['phone']
            updated_fields.append('phone')
        
        # Save registration if any fields were updated
        if updated_fields:
            registration.save()
            logger.info(f"Registration {registration.id} saved. New name: '{registration.name}'")
            # Refresh from database to ensure we have the latest data
            registration.refresh_from_db()
            logger.info(f"After refresh, registration name: '{registration.name}'")
        
        # Update attendance date if provided
        attendance_updated = False
        if 'attended_date' in data:
            attendance_id = data.get('attendance_id')
            
            if attendance_id:
                # Update specific attendance record
                try:
                    attendance = Attendance.objects.get(id=attendance_id, registration=registration)
                    attendance.date = data['attended_date']
                    attendance.save()
                    attendance_updated = True
                    updated_fields.append(f'attended_date (attendance_id: {attendance_id})')
                except Attendance.DoesNotExist:
                    return Response(
                        {'error': f'Attendance record with ID {attendance_id} not found for this registration'},
                        status=status.HTTP_404_NOT_FOUND
                    )
            else:
                # Update first attendance record
                first_attendance = Attendance.objects.filter(registration=registration).order_by('date').first()
                if first_attendance:
                    first_attendance.date = data['attended_date']
                    first_attendance.save()
                    attendance_updated = True
                    updated_fields.append(f'attended_date (attendance_id: {first_attendance.id})')
                else:
                    return Response(
                        {'error': 'No attendance records found for this registration'},
                        status=status.HTTP_404_NOT_FOUND
                    )
        
        # Refresh registration from database to ensure latest data
        registration.refresh_from_db()
        
        # Prepare response
        response_serializer = RegistrationResponseSerializer(registration)
        attendances = Attendance.objects.filter(registration=registration)
        attendance_serializer = AttendanceSerializer(attendances, many=True)
        
        response_data = {
            'message': 'Certificate information updated successfully',
            'updated_fields': updated_fields,
            'registration': response_serializer.data,
            'attendances': attendance_serializer.data,
            'total_attendances': attendances.count()
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error editing certificate: {str(e)}")
        return Response(
            {'error': 'Failed to update certificate', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ============================================================================
# COLLEGE API VIEWS
# ============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def create_college(request):
    """
    Create a new college
    """
    serializer = CollegeSerializer(data=request.data)
    if serializer.is_valid():
        college = serializer.save()
        response_serializer = CollegeResponseSerializer(college)
        return Response({
            'message': 'College created successfully',
            'college': response_serializer.data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_colleges(request):
    """
    Get list of all colleges
    """
    colleges = College.objects.all()
    serializer = CollegeResponseSerializer(colleges, many=True)
    return Response({
        'total_colleges': colleges.count(),
        'colleges': serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_college(request, college_id):
    """
    Get a specific college by ID
    """
    try:
        college = College.objects.get(id=college_id)
        serializer = CollegeResponseSerializer(college)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except College.DoesNotExist:
        return Response(
            {'error': 'College not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['PUT', 'PATCH'])
@permission_classes([AllowAny])
def update_college(request, college_id):
    """
    Update a college (PUT for full update, PATCH for partial update)
    """
    try:
        college = College.objects.get(id=college_id)
        serializer = CollegeSerializer(college, data=request.data, partial=True)
        if serializer.is_valid():
            updated_college = serializer.save()
            response_serializer = CollegeResponseSerializer(updated_college)
            return Response({
                'message': 'College updated successfully',
                'college': response_serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except College.DoesNotExist:
        return Response(
            {'error': 'College not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_college(request, college_id):
    """
    Delete a college
    """
    try:
        college = College.objects.get(id=college_id)
        college_data = {
            'id': college.id,
            'collagename': college.collagename,
            'username': college.username,
            'email': college.email
        }
        college.delete()
        return Response({
            'message': 'College deleted successfully',
            'deleted_college': college_data
        }, status=status.HTTP_200_OK)
    except College.DoesNotExist:
        return Response(
            {'error': 'College not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error deleting college: {str(e)}")
        return Response(
            {'error': 'Failed to delete college', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def college_login(request):
    """
    Login endpoint for registered colleges
    Accepts: username, password
    Returns: College information (without password)
    """
    serializer = CollegeLoginSerializer(data=request.data)
    if serializer.is_valid():
        college = serializer.validated_data['college']
        response_serializer = CollegeResponseSerializer(college)
        return Response({
            'message': 'Login successful',
            'college': response_serializer.data
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ============================================================================
# PROGRAM API VIEWS
# ============================================================================


@api_view(['POST'])
@permission_classes([AllowAny])
def create_program(request):
    """
    Create a new program with collageday, arts_day, english_day
    """
    serializer = ProgramSerializer(data=request.data)
    if serializer.is_valid():
        program = serializer.save()
        response_serializer = ProgramResponseSerializer(program)
        return Response({
            'message': 'Program created successfully',
            'program': response_serializer.data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_programs(request):
    """
    List all programs
    """
    programs = Program.objects.all()
    serializer = ProgramResponseSerializer(programs, many=True)
    return Response({
        'total_programs': programs.count(),
        'programs': serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_program(request, program_id):
    """
    Get a specific program by ID
    """
    try:
        program = Program.objects.get(id=program_id)
        serializer = ProgramResponseSerializer(program)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Program.DoesNotExist:
        return Response(
            {'error': 'Program not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['PUT', 'PATCH'])
@permission_classes([AllowAny])
def update_program(request, program_id):
    """
    Update a program (PUT for full update, PATCH for partial update)
    """
    try:
        program = Program.objects.get(id=program_id)
        serializer = ProgramSerializer(program, data=request.data, partial=True)
        if serializer.is_valid():
            updated_program = serializer.save()
            response_serializer = ProgramResponseSerializer(updated_program)
            return Response({
                'message': 'Program updated successfully',
                'program': response_serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Program.DoesNotExist:
        return Response(
            {'error': 'Program not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_program(request, program_id):
    """
    Delete a program by ID
    """
    try:
        program = Program.objects.get(id=program_id)
        program_data = {
            'id': program.id,
            'collageday': program.collageday,
            'arts_day': program.arts_day,
            'english_day': program.english_day,
        }
        program.delete()
        return Response({
            'message': 'Program deleted successfully',
            'deleted_program': program_data
        }, status=status.HTTP_200_OK)
    except Program.DoesNotExist:
        return Response(
            {'error': 'Program not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error deleting program: {str(e)}")
        return Response(
            {'error': 'Failed to delete program', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ============================================================================
# CAMPAIGN API VIEWS
# ============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def create_campaign(request):
    """
    Create a new campaign with name, registration_start, and registration_end
    """
    # Check if request body is empty
    if not request.data:
        return Response(
            {
                'error': 'Request body is empty',
                'message': 'Please provide JSON data with name, registration_start, and registration_end fields',
                'example': {
                    'name': 'Spring 2025 Registration',
                    'registration_start': '2025-01-01T00:00:00Z',
                    'registration_end': '2025-01-31T23:59:59Z'
                }
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    serializer = CampaignSerializer(data=request.data)
    if serializer.is_valid():
        campaign = serializer.save()
        response_serializer = CampaignResponseSerializer(campaign)
        return Response({
            'message': 'Campaign created successfully',
            'campaign': response_serializer.data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_campaigns(request):
    """
    List all campaigns
    """
    campaigns = Campaign.objects.all()
    serializer = CampaignResponseSerializer(campaigns, many=True)
    return Response({
        'total_campaigns': campaigns.count(),
        'campaigns': serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_campaign(request, campaign_id):
    """
    Get a specific campaign by ID
    """
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        serializer = CampaignResponseSerializer(campaign)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Campaign.DoesNotExist:
        return Response(
            {'error': 'Campaign not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['PUT', 'PATCH'])
@permission_classes([AllowAny])
def update_campaign(request, campaign_id):
    """
    Update a campaign (PUT for full update, PATCH for partial update)
    """
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        serializer = CampaignSerializer(campaign, data=request.data, partial=True)
        if serializer.is_valid():
            updated_campaign = serializer.save()
            response_serializer = CampaignResponseSerializer(updated_campaign)
            return Response({
                'message': 'Campaign updated successfully',
                'campaign': response_serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Campaign.DoesNotExist:
        return Response(
            {'error': 'Campaign not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def edit_campaign(request, campaign_id):
    """
    Edit/Update a campaign using POST method (allows partial updates)
    """
    # Check if request body is empty
    if not request.data:
        return Response(
            {
                'error': 'Request body is empty',
                'message': 'Please provide JSON data with fields to update (name, registration_start, registration_end)',
                'example': {
                    'name': 'Updated Campaign Name',
                    'registration_start': '2025-01-01T00:00:00Z',
                    'registration_end': '2025-01-31T23:59:59Z'
                }
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        serializer = CampaignSerializer(campaign, data=request.data, partial=True)
        if serializer.is_valid():
            updated_campaign = serializer.save()
            response_serializer = CampaignResponseSerializer(updated_campaign)
            return Response({
                'message': 'Campaign updated successfully',
                'campaign': response_serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Campaign.DoesNotExist:
        return Response(
            {'error': 'Campaign not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_campaign(request, campaign_id):
    """
    Delete a campaign by ID
    """
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        campaign_data = {
            'id': campaign.id,
            'name': campaign.name,
            'registration_start': campaign.registration_start.isoformat(),
            'registration_end': campaign.registration_end.isoformat(),
        }
        campaign.delete()
        return Response({
            'message': 'Campaign deleted successfully',
            'deleted_campaign': campaign_data
        }, status=status.HTTP_200_OK)
    except Campaign.DoesNotExist:
        return Response(
            {'error': 'Campaign not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error deleting campaign: {str(e)}")
        return Response(
            {'error': 'Failed to delete campaign', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
