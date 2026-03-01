from django.db import models
from django.utils import timezone
import uuid

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending_payment', 'Awaiting M-Pesa'),
        ('paid', 'Paid - Vendor Pending'),
        ('vendor_confirmed', 'Preparing'),
        ('rider_assigned', 'Rider Assigned'),
        ('picked_up', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('failed', 'Payment Failed')
    ]
    
    order_id = models.CharField(max_length=20, unique=True, default=uuid.uuid4, editable=False)
    
    # Use string references instead of direct imports
    customer = models.ForeignKey('core.CustomerProfile', on_delete=models.PROTECT, related_name='orders')
    vendor = models.ForeignKey('core.VendorProfile', on_delete=models.PROTECT, related_name='orders')
    rider = models.ForeignKey('core.RiderProfile', null=True, blank=True, on_delete=models.SET_NULL, related_name='deliveries')
    
    # Location snapshots at order time
    delivery_lat = models.FloatField()
    delivery_lng = models.FloatField()
    delivery_address = models.CharField(max_length=200)
    delivery_landmark = models.CharField(max_length=100, blank=True)
    
    # Financial
    subtotal = models.IntegerField(help_text="In KES")
    delivery_fee = models.IntegerField(help_text="In KES")
    service_fee = models.IntegerField(help_text="In KES")
    total = models.IntegerField(help_text="In KES")
    payment_method = models.CharField(max_length=20, choices=[('mpesa', 'M-Pesa'), ('cash', 'Cash on Delivery')])
    mpesa_receipt = models.CharField(max_length=50, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending_payment')
    
    # Timing
    created_at = models.DateTimeField(auto_now_add=True)
    vendor_confirmed_at = models.DateTimeField(null=True, blank=True)
    rider_assigned_at = models.DateTimeField(null=True, blank=True)
    picked_up_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    # Flags
    is_late = models.BooleanField(default=False)
    support_flag = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Order {self.order_id} - {self.status}"
    
    class Meta:
        ordering = ['-created_at']

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey('core.MenuItem', on_delete=models.PROTECT)
    quantity = models.IntegerField()
    price_at_time = models.IntegerField(help_text="Price in KES at time of order")
    special_instructions = models.CharField(max_length=200, blank=True)
    
    def __str__(self):
        return f"{self.quantity}x {self.menu_item.name}"