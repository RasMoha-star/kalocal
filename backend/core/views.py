from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.core.cache import cache
from django.contrib.auth import get_user_model
import random
import requests
from django.conf import settings
from datetime import datetime, timedelta
from .models import CustomerProfile, VendorProfile, RiderProfile
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

User = get_user_model()

class AuthViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'])
    def request_otp(self, request):
        """Step 1: User enters phone number"""
        phone = request.data.get('phone_number')
        
        # Validate Kenyan number format (simple check)
        if not phone or len(phone) != 10 or not phone.startswith('07'):
            return Response(
                {'error': 'Invalid phone number. Use 07XXXXXXXX format'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Generate 6-digit OTP
        otp = ''.join([str(random.randint(0, 9)) for _ in range(6)])
        
        # Store in cache with 5 minute expiry
        cache.set(f'otp_{phone}', otp, timeout=300)
        
        # In development, just print OTP to console
        print(f"OTP for {phone}: {otp}")
        
        return Response({'message': 'OTP sent', 'debug_otp': otp})
    
    @action(detail=False, methods=['post'])
    def verify_otp(self, request):
        """Step 2: Verify OTP and create/return user"""
        phone = request.data.get('phone_number')
        otp = request.data.get('otp')
        role = request.data.get('role', 'customer')
        
        if not phone or not otp:
            return Response(
                {'error': 'Phone number and OTP required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check OTP
        cached_otp = cache.get(f'otp_{phone}')
        if not cached_otp or cached_otp != otp:
            return Response(
                {'error': 'Invalid or expired OTP'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get or create user
        user, created = User.objects.get_or_create(
            phone_number=phone,
            defaults={
                'username': phone,
                'role': role
            }
        )
        
        # If user exists but role is different, update?
        if not created and user.role != role:
            user.role = role
            user.save()
        
        # If new user and role is vendor/rider, set pending approval
        if created and role in ['vendor', 'rider']:
            user.is_approved = False
            user.save()
        elif created:
            # Customers auto-approved
            user.is_approved = True
            user.save()
        
        # Generate JWT token using SimpleJWT
        token = AccessToken.for_user(user)
        token['phone'] = user.phone_number
        token['role'] = user.role
        
        # Convert token to string for JSON serialization
        token_str = str(token)
        
        # Clear OTP
        cache.delete(f'otp_{phone}')
        
        return Response({
            'token': token_str,
            'is_new_user': created,
            'role': user.role,
            'is_approved': user.is_approved
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current user info"""
        user = request.user
        data = {
            'id': user.id,
            'phone_number': user.phone_number,
            'role': user.role,
            'is_approved': user.is_approved,
            'is_authenticated': True
        }
        
        # Add profile data if exists
        if user.role == 'customer' and hasattr(user, 'customer_profile'):
            profile = user.customer_profile
            data['profile'] = {
                'full_name': profile.full_name,
                'address': profile.default_address_text,
                'landmark': profile.landmark,
                'latitude': profile.default_latitude,
                'longitude': profile.default_longitude
            }
        elif user.role == 'vendor' and hasattr(user, 'vendor_profile'):
            profile = user.vendor_profile
            data['profile'] = {
                'business_name': profile.business_name,
                'is_open': profile.is_open,
                'acceptance_rate': profile.acceptance_rate
            }
        elif user.role == 'rider' and hasattr(user, 'rider_profile'):
            profile = user.rider_profile
            data['profile'] = {
                'full_name': profile.full_name,
                'is_online': profile.is_online,
                'total_deliveries': profile.total_deliveries
            }
        
        return Response(data)

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    return Response({"status": "alive", "message": "KaLocal API is running"})