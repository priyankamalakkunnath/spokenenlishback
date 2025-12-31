from django.contrib import admin
from .models import Registration, Attendance, College, Program, Campaign


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone', 'campaign', 'status', 'registration_id', 'created_at']
    list_filter = ['status', 'created_at', 'campaign']
    search_fields = ['name', 'email', 'phone', 'registration_id']
    readonly_fields = ['token', 'registration_id', 'created_at', 'updated_at', 'completed_at']
    fieldsets = (
        ('Campaign', {
            'fields': ('campaign',)
        }),
        ('Initial Registration', {
            'fields': ('name', 'email', 'phone', 'token', 'status')
        }),
        ('Complete Registration', {
            'fields': ('place', 'college', 'department')
        }),
        ('QR Code & ID', {
            'fields': ('qr_code', 'registration_id')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'completed_at')
        }),
    )


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['registration', 'registration_name', 'date', 'marked_at', 'location']
    list_filter = ['date', 'marked_at']
    search_fields = ['registration__name', 'registration__registration_id', 'registration__email', 'location']
    readonly_fields = ['marked_at', 'date']
    date_hierarchy = 'date'
    
    def registration_name(self, obj):
        return obj.registration.name
    registration_name.short_description = 'Name'
    
    fieldsets = (
        ('Attendance Information', {
            'fields': ('registration', 'date', 'marked_at', 'location', 'notes')
        }),
    )


@admin.register(College)
class CollegeAdmin(admin.ModelAdmin):
    list_display = ['collagename', 'username', 'email', 'phone', 'created_at']
    list_filter = ['created_at']
    search_fields = ['collagename', 'username', 'email', 'phone']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('College Information', {
            'fields': ('collagename', 'username', 'password', 'email', 'phone')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ['collageday', 'arts_day', 'english_day', 'created_at']
    list_filter = ['created_at']
    search_fields = ['collageday', 'arts_day', 'english_day']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Program Days', {
            'fields': ('collageday', 'arts_day', 'english_day')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ['name', 'registration_start', 'registration_end', 'is_registration_open_display', 'created_at']
    list_filter = ['created_at', 'registration_start', 'registration_end']
    search_fields = ['name']
    readonly_fields = ['created_at', 'updated_at', 'is_registration_open_display']
    fieldsets = (
        ('Campaign Information', {
            'fields': ('name', 'registration_start', 'registration_end')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
        ('Status', {
            'fields': ('is_registration_open_display',),
            'classes': ('collapse',)
        }),
    )
    date_hierarchy = 'registration_start'
    
    def is_registration_open_display(self, obj):
        """Display registration status"""
        if obj.is_registration_open():
            return "✅ Open"
        elif obj.is_registration_closed():
            return "❌ Closed"
        else:
            return "⏳ Not Started"
    is_registration_open_display.short_description = 'Registration Status'
