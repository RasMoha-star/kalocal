from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, CustomerProfile, VendorProfile, RiderProfile, Category, MenuItem

class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ('phone_number', 'role', 'is_approved', 'is_staff')
    list_filter = ('role', 'is_approved', 'is_staff')
    
    # Define the fields to use in the admin
    fieldsets = (
        (None, {'fields': ('phone_number', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'role', 'is_approved')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone_number', 'password1', 'password2', 'role', 'is_approved'),
        }),
    )
    
    search_fields = ('phone_number',)
    ordering = ('phone_number',)
    filter_horizontal = ('groups', 'user_permissions',)

# Register your models
admin.site.register(User, CustomUserAdmin)
admin.site.register(CustomerProfile)
admin.site.register(VendorProfile)
admin.site.register(RiderProfile)
admin.site.register(Category)
admin.site.register(MenuItem)