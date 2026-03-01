from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
import uuid

class UserManager(BaseUserManager):
    """Custom user manager where phone_number is the unique identifier"""
    
    def create_user(self, phone_number, password=None, **extra_fields):
        """Create and save a regular user with phone_number and password"""
        if not phone_number:
            raise ValueError('The Phone number must be set')
        
        # Set a dummy username to satisfy Django
        extra_fields['username'] = phone_number
        
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, phone_number, password=None, **extra_fields):
        """Create and save a superuser with phone_number and password"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_approved', True)
        extra_fields.setdefault('role', 'admin')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(phone_number, password, **extra_fields)

class User(AbstractUser):
    """Single user table with role-based permissions"""
    username = models.CharField(max_length=150, blank=True, null=True)  # Keep but make optional
    phone_number = models.CharField(max_length=15, unique=True)
    role = models.CharField(max_length=20, choices=[
        ('customer', 'Customer'),
        ('vendor', 'Vendor'),
        ('rider', 'Rider'),
        ('admin', 'Admin')
    ], default='customer')
    is_approved = models.BooleanField(default=False)  # For vendors/riders
    created_at = models.DateTimeField(auto_now_add=True)
    
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = []  # No email required
    
    objects = UserManager()  # Add the custom manager
    
    def __str__(self):
        return f"{self.phone_number} - {self.role}"

class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    full_name = models.CharField(max_length=100)
    default_latitude = models.FloatField()
    default_longitude = models.FloatField()
    default_address_text = models.CharField(max_length=200)
    landmark = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.full_name

class VendorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='vendor_profile')
    business_name = models.CharField(max_length=100)
    owner_name = models.CharField(max_length=100)
    business_phone = models.CharField(max_length=15)
    latitude = models.FloatField()
    longitude = models.FloatField()
    full_address = models.TextField()
    permit_photo = models.ImageField(upload_to='kyc/permits/')
    is_open = models.BooleanField(default=False)  # Manual toggle
    acceptance_rate = models.FloatField(default=100.0)  # Auto-calculated
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.business_name

class RiderProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='rider_profile')
    full_name = models.CharField(max_length=100)
    id_number = models.CharField(max_length=20)
    guarantor_phone = models.CharField(max_length=15)
    id_photo = models.ImageField(upload_to='kyc/ids/')
    selfie_photo = models.ImageField(upload_to='kyc/selfies/')
    is_online = models.BooleanField(default=False)
    current_latitude = models.FloatField(null=True, blank=True)
    current_longitude = models.FloatField(null=True, blank=True)
    total_deliveries = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.full_name

class Category(models.Model):
    name = models.CharField(max_length=50)
    icon = models.CharField(max_length=50, help_text="Emoji or simple icon name")
    
    def __str__(self):
        return self.name

class MenuItem(models.Model):
    vendor = models.ForeignKey(VendorProfile, on_delete=models.CASCADE, related_name='menu_items')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200, blank=True)
    price = models.IntegerField(help_text="Price in KES")
    is_available = models.BooleanField(default=True)  # CRITICAL: Out of stock toggle
    image = models.ImageField(upload_to='menu/', null=True, blank=True)
    preparation_time_minutes = models.IntegerField(default=15)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.vendor.business_name}"