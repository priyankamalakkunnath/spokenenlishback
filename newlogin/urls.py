from django.urls import path
from . import views

app_name = 'newlogin'

urlpatterns = [
    # API endpoints
    path('api/register/', views.initial_registration, name='initial_registration'),
    path('api/complete-registration/<str:token>/', views.complete_registration, name='complete_registration'),
    path('api/registration-status/<str:token>/', views.get_registration_status, name='registration_status'),
    path('api/delete-registration/<str:token>/', views.delete_registration, name='delete_registration'),
    path('api/delete-face-recognition/', views.delete_face_recognition, name='delete_face_recognition'),
    path('api/mark-attendance/', views.mark_attendance, name='mark_attendance'),
    path('api/attendance/', views.get_attendance_list, name='attendance_list'),
    path('api/attendance/<str:registration_id>/', views.get_attendance_list, name='attendance_by_registration'),
    path('api/delete-attendance/<int:attendance_id>/', views.delete_attendance, name='delete_attendance'),
    path('api/delete-attendance/', views.delete_attendance, name='delete_attendance_by_body'),
    
    # Web pages
    path('complete-registration/<str:token>/', views.complete_registration_form, name='complete_registration_form'),
    path('id-card/<str:token>/', views.id_card, name='id_card'),
    path('download-id-card/<str:token>/', views.download_id_card, name='download_id_card'),
    path('certificate/<str:token>/', views.certificate, name='certificate'),
    path('download-certificate/<str:token>/', views.download_certificate, name='download_certificate'),
    path('test-attendance/', views.test_attendance, name='test_attendance'),
    path('view-attendance/', views.view_attendance, name='view_attendance'),
    path('qr-scanner/', views.qr_scanner, name='qr_scanner'),
    
    # Certificate API
    path('api/send-certificates/', views.send_certificates_to_all, name='send_certificates_to_all'),
    path('api/edit-certificate/<str:token>/', views.edit_certificate, name='edit_certificate'),
    
    # Program Review API
    path('api/program-review/<str:token>/', views.submit_program_review, name='submit_program_review'),

    # Mode Settings API (QR vs Face)
    path('api/mode-settings/', views.mode_settings, name='mode_settings'),
    
    # College API
    path('api/college/', views.create_college, name='create_college'),
    path('api/college/login/', views.college_login, name='college_login'),
    path('api/college/list/', views.list_colleges, name='list_colleges'),
    path('api/college/<int:college_id>/', views.get_college, name='get_college'),
    path('api/college/<int:college_id>/update/', views.update_college, name='update_college'),
    path('api/college/<int:college_id>/delete/', views.delete_college, name='delete_college'),

    # Program API
    path('api/program/', views.create_program, name='create_program'),
    path('api/program/list/', views.list_programs, name='list_programs'),
    path('api/program/<int:program_id>/', views.get_program, name='get_program'),
    path('api/program/<int:program_id>/update/', views.update_program, name='update_program'),
    path('api/program/<int:program_id>/delete/', views.delete_program, name='delete_program'),
    
    # Campaign API
    path('api/campaign/', views.create_campaign, name='create_campaign'),
    path('api/campaign/list/', views.list_campaigns, name='list_campaigns'),
    path('api/campaign/<int:campaign_id>/', views.get_campaign, name='get_campaign'),
    path('api/campaign/<int:campaign_id>/update/', views.update_campaign, name='update_campaign'),
    path('api/campaign/<int:campaign_id>/edit/', views.edit_campaign, name='edit_campaign'),
    path('api/campaign/<int:campaign_id>/delete/', views.delete_campaign, name='delete_campaign'),
]

