from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    business_name = models.CharField(max_length=255, default='My Business')
    
    class Meta:
        db_table = 'user_profiles'
    
    def __str__(self):
        return f"{self.user.username} - {self.business_name}"

class Broadcast(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='broadcasts', null=True)
    campaign_name = models.CharField(max_length=255)
    template_id = models.CharField(max_length=100)
    outlets = models.TextField(null=True, blank=True)  # Store as JSON/comma-separated
    audience_type = models.CharField(max_length=20)
    selected_groups = models.TextField(null=True, blank=True)
    selected_customers = models.TextField(null=True, blank=True)
    schedule_type = models.CharField(max_length=10)
    trigger_type = models.CharField(max_length=50, null=True, blank=True)
    trigger_timing = models.TextField(null=True, blank=True)
    appointment_status = models.CharField(max_length=50, null=True, blank=True)
    scheduled_date = models.DateField(null=True, blank=True)
    scheduled_time = models.TimeField(null=True, blank=True)
    sandbox_mode = models.BooleanField(default=True)
    status = models.CharField(max_length=20, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'broadcasts'
        indexes = [
            models.Index(fields=['-created_at'], name='idx_broadcasts_created_at'),
        ]

    def __str__(self):
        return self.campaign_name

class MessageLog(models.Model):
    broadcast = models.ForeignKey(Broadcast, on_delete=models.CASCADE, related_name='logs')
    customer_name = models.CharField(max_length=255)
    customer_phone = models.CharField(max_length=20)
    branch = models.CharField(max_length=100, null=True, blank=True)
    template_name = models.CharField(max_length=255, null=True, blank=True)
    status = models.CharField(max_length=20, default='pending')
    scheduled_time = models.DateTimeField(null=True, blank=True)
    sent_time = models.DateTimeField(null=True, blank=True)
    delivered_time = models.DateTimeField(null=True, blank=True)
    read_time = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
    whatsapp_message_id = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'message_logs'
        indexes = [
            models.Index(fields=['broadcast', 'status'], name='idx_msg_logs_brd_stat'),
            models.Index(fields=['customer_phone'], name='idx_message_logs_phone'),
            models.Index(fields=['status'], name='idx_message_logs_status'),
        ]

    def __str__(self):
        return f"{self.customer_name} - {self.status}"

class BusinessProfile(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='business_profiles', null=True)
    name = models.CharField(max_length=255, default='My Business')
    email = models.EmailField(null=True, blank=True)
    mobile = models.CharField(max_length=20, default='')
    location = models.CharField(max_length=255, default='')
    description = models.TextField(null=True, blank=True)
    logo = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class PlateformTemplate(models.Model):
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=50)
    language = models.CharField(max_length=10, default='EN')
    status = models.CharField(max_length=20, default='APPROVED')
    components = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('in-progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    SOURCE_CHOICES = [
        ('whatsapp', 'WhatsApp'),
        ('mobile_app', 'Mobile App'),
        ('web', 'Web Dashboard'),
        ('phone', 'Phone Call'),
    ]
    
    CUSTOMER_TYPE_CHOICES = [
        ('normal', 'Normal'),
        ('vip', 'VIP'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments', null=True)
    
    # Customer Information
    customer_name = models.CharField(max_length=255)
    customer_phone = models.CharField(max_length=20)
    customer_email = models.EmailField(null=True, blank=True)
    customer_type = models.CharField(max_length=10, choices=CUSTOMER_TYPE_CHOICES, default='normal')
    
    # Appointment Details
    service = models.CharField(max_length=255)
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    duration = models.IntegerField(help_text='Duration in minutes')
    
    # Assignment
    staff_name = models.CharField(max_length=255, null=True, blank=True)
    staff_id = models.CharField(max_length=50, null=True, blank=True)
    branch = models.CharField(max_length=255, null=True, blank=True)
    
    # Status & Source
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='web')
    
    # Additional Information
    notes = models.TextField(null=True, blank=True)
    whatsapp_message_id = models.CharField(max_length=255, null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'appointments'
        ordering = ['-appointment_date', '-appointment_time']
        indexes = [
            models.Index(fields=['customer_phone'], name='idx_apt_phone'),
            models.Index(fields=['status'], name='idx_apt_status'),
            models.Index(fields=['appointment_date'], name='idx_apt_date'),
            models.Index(fields=['staff_id'], name='idx_apt_staff'),
            models.Index(fields=['branch'], name='idx_apt_branch'),
        ]
    
    def __str__(self):
        return f"{self.customer_name} - {self.service} on {self.appointment_date}"

class ExternalSystem(models.Model):
    SYSTEM_TYPE_CHOICES = [
        ('billing', 'Billing System'),
        ('ecommerce', 'E-commerce'),
        ('crm', 'CRM'),
        ('erp', 'ERP'),
        ('custom', 'Custom API'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='external_systems', null=True)
    name = models.CharField(max_length=255)
    system_type = models.CharField(max_length=50, choices=SYSTEM_TYPE_CHOICES)
    base_url = models.URLField(help_text='Base API URL of the external system')
    api_key = models.CharField(max_length=500, null=True, blank=True)
    auth_token = models.TextField(null=True, blank=True)
    endpoints = models.JSONField(default=list, help_text='List of endpoint configurations')
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'external_systems'
    
    def __str__(self):
        return f"{self.name} ({self.system_type})"

class AuthToken(models.Model):
    token = models.CharField(max_length=500, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='auth_tokens', null=True)
    user_email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'auth_tokens'
    
    def __str__(self):
        return f"{self.user_email} - {self.token[:20]}..."

class ColumnPreference(models.Model):
    system_id = models.IntegerField()
    endpoint_index = models.IntegerField()
    visible_columns = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'column_preferences'
        unique_together = ['system_id', 'endpoint_index']
    
    def __str__(self):
        return f"Columns for System {self.system_id} Endpoint {self.endpoint_index}"

class AudienceEndpointConfig(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='audience_config')
    system_id = models.IntegerField()
    endpoint_index = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'audience_endpoint_config'
    
    def __str__(self):
        return f"Audience config for {self.user.username}"

