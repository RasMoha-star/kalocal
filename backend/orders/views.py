from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from django.utils import timezone
from geopy.distance import distance
from core.models import VendorProfile, RiderProfile, MenuItem, CustomerProfile
from .models import Order, OrderItem
import requests
from django.conf import settings
import base64
from datetime import datetime
import json

# Rest of your views.py code remains exactly the same...

class VendorViewSet(viewsets.ReadOnlyModelViewSet):
    """List nearby open vendors"""
    permission_classes = [IsAuthenticated]
    serializer_class = None  # You'll need to create serializers
    
    def get_queryset(self):
        lat = self.request.query_params.get('lat')
        lng = self.request.query_params.get('lng')
        
        if not lat or not lng:
            return VendorProfile.objects.none()
        
        # Get all open vendors
        vendors = VendorProfile.objects.filter(
            is_open=True,
            user__is_approved=True
        )
        
        # Calculate distance and filter to 5km radius
        vendors_with_distance = []
        for vendor in vendors:
            dist = distance(
                (float(lat), float(lng)), 
                (vendor.latitude, vendor.longitude)
            ).km
            if dist <= 5:  # 5km radius for Menengai
                vendors_with_distance.append({
                    'vendor': vendor,
                    'distance': round(dist, 1)
                })
        
        # Sort by distance
        vendors_with_distance.sort(key=lambda x: x['distance'])
        return [v['vendor'] for v in vendors_with_distance]
    
    def list(self, request):
        vendors = self.get_queryset()
        data = []
        for vendor in vendors:
            data.append({
                'id': vendor.id,
                'business_name': vendor.business_name,
                'latitude': vendor.latitude,
                'longitude': vendor.longitude,
                'is_open': vendor.is_open,
                'distance': self.get_distance(request, vendor)
            })
        return Response(data)
    
    def get_distance(self, request, vendor):
        lat = request.query_params.get('lat')
        lng = request.query_params.get('lng')
        if lat and lng:
            dist = distance((float(lat), float(lng)), (vendor.latitude, vendor.longitude)).km
            return round(dist, 1)
        return None

class MenuViewSet(viewsets.ReadOnlyModelViewSet):
    """Get vendor menu with availability"""
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        vendor_id = request.query_params.get('vendor_id')
        if not vendor_id:
            return Response({'error': 'vendor_id required'}, status=400)
        
        items = MenuItem.objects.filter(
            vendor_id=vendor_id,
            is_available=True
        ).select_related('category')
        
        data = []
        for item in items:
            data.append({
                'id': item.id,
                'name': item.name,
                'description': item.description,
                'price': item.price,
                'category': item.category.name if item.category else 'Other',
                'preparation_time': item.preparation_time_minutes,
                'image': item.image.url if item.image else None
            })
        
        return Response(data)

class OrderViewSet(viewsets.ModelViewSet):
    """Create and track orders"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'customer':
            return Order.objects.filter(customer=user.customer_profile)
        elif user.role == 'vendor':
            return Order.objects.filter(vendor=user.vendor_profile)
        elif user.role == 'rider':
            return Order.objects.filter(rider=user.rider_profile)
        return Order.objects.none()
    
    def create(self, request):
        """Checkout endpoint"""
        user = request.user
        
        # Ensure user has customer profile
        if not hasattr(user, 'customer_profile'):
            return Response({'error': 'Customer profile required'}, status=400)
        
        # Get cart items from request
        items_data = request.data.get('items', [])
        if not items_data:
            return Response({'error': 'Cart is empty'}, status=400)
        
        # Validate all items from single vendor
        vendor_id = items_data[0].get('vendor_id')
        for item in items_data:
            if item.get('vendor_id') != vendor_id:
                return Response({'error': 'All items must be from same vendor'}, status=400)
        
        # Calculate totals
        subtotal = 0
        order_items = []
        
        for item_data in items_data:
            try:
                menu_item = MenuItem.objects.get(id=item_data['item_id'], vendor_id=vendor_id)
            except MenuItem.DoesNotExist:
                return Response({'error': f"Item {item_data['item_id']} not found"}, status=400)
            
            if not menu_item.is_available:
                return Response({'error': f'{menu_item.name} is no longer available'}, status=400)
            
            quantity = item_data.get('quantity', 1)
            item_subtotal = menu_item.price * quantity
            subtotal += item_subtotal
            
            order_items.append({
                'menu_item': menu_item,
                'quantity': quantity,
                'price': menu_item.price,
                'instructions': item_data.get('instructions', '')
            })
        
        # Simple fee structure
        distance_km = float(request.data.get('distance_km', 2))
        delivery_fee = 50 if distance_km < 2 else 80
        service_fee = 20
        total = subtotal + delivery_fee + service_fee
        
        # Get vendor
        try:
            vendor = VendorProfile.objects.get(id=vendor_id)
        except VendorProfile.DoesNotExist:
            return Response({'error': 'Vendor not found'}, status=400)
        
        # Create order
        order = Order.objects.create(
            customer=user.customer_profile,
            vendor=vendor,
            delivery_lat=float(request.data['delivery_lat']),
            delivery_lng=float(request.data['delivery_lng']),
            delivery_address=request.data['delivery_address'],
            delivery_landmark=request.data.get('landmark', ''),
            subtotal=subtotal,
            delivery_fee=delivery_fee,
            service_fee=service_fee,
            total=total,
            payment_method=request.data['payment_method'],
            status='pending_payment'
        )
        
        # Create order items
        for item in order_items:
            OrderItem.objects.create(
                order=order,
                menu_item=item['menu_item'],
                quantity=item['quantity'],
                price_at_time=item['price'],
                special_instructions=item['instructions']
            )
        
        # Trigger M-Pesa if selected
        if request.data['payment_method'] == 'mpesa':
            self.trigger_mpesa_push(order, user.phone_number)
        
        return Response({
            'order_id': order.order_id,
            'total': total,
            'status': 'pending_payment'
        })
    
    def trigger_mpesa_push(self, order, phone):
        """STK Push via Safaricom API"""
        # Format phone (remove 0, add 254)
        if phone.startswith('0'):
            phone = '254' + phone[1:]
        
        # This is a placeholder - implement actual Daraja API here
        print(f"STK Push triggered for {phone} - Amount: {order.total}")
        
        # In production, you'd call Safaricom API:
        """
        import requests
        import base64
        from datetime import datetime
        
        # Get token
        auth = base64.b64encode(f"{settings.MPESA_CONSUMER_KEY}:{settings.MPESA_CONSUMER_SECRET}".encode()).decode()
        token_response = requests.get(
            'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials',
            headers={'Authorization': f'Basic {auth}'}
        )
        token = token_response.json().get('access_token')
        
        # Generate password
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password = base64.b64encode(
            f"{settings.MPESA_SHORTCODE}{settings.MPESA_PASSKEY}{timestamp}".encode()
        ).decode()
        
        # STK Push
        payload = {
            "BusinessShortCode": settings.MPESA_SHORTCODE,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": order.total,
            "PartyA": phone,
            "PartyB": settings.MPESA_SHORTCODE,
            "PhoneNumber": phone,
            "CallBackURL": "https://your-domain.com/mpesa/callback",
            "AccountReference": order.order_id[:12],
            "TransactionDesc": "KaLocal Food"
        }
        
        stk_response = requests.post(
            'https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest',
            json=payload,
            headers={'Authorization': f'Bearer {token}'}
        )
        """
    
    @action(detail=True, methods=['get'])
    def track(self, request, pk=None):
        """Get order tracking info"""
        order = self.get_object()
        
        data = {
            'order_id': order.order_id,
            'status': order.status,
            'created_at': order.created_at,
            'vendor_confirmed_at': order.vendor_confirmed_at,
            'rider_assigned_at': order.rider_assigned_at,
            'picked_up_at': order.picked_up_at,
            'delivered_at': order.delivered_at,
            'vendor': {
                'name': order.vendor.business_name,
                'phone': order.vendor.business_phone,
                'latitude': order.vendor.latitude,
                'longitude': order.vendor.longitude
            }
        }
        
        if order.rider:
            data['rider'] = {
                'name': order.rider.full_name,
                'phone': order.rider.user.phone_number,
                'latitude': order.rider.current_latitude,
                'longitude': order.rider.current_longitude
            }
        
        return Response(data)

class VendorOrderViewSet(viewsets.ReadOnlyModelViewSet):
    """Orders for a specific vendor"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if not hasattr(user, 'vendor_profile'):
            return Order.objects.none()
        
        return Order.objects.filter(
            vendor=user.vendor_profile,
            status__in=['paid', 'vendor_confirmed', 'rider_assigned', 'picked_up']
        ).order_by('-created_at')
    
    @action(detail=True, methods=['post'])
    def confirm_order(self, request, pk=None):
        """Vendor accepts order"""
        order = self.get_object()
        
        if order.status != 'paid':
            return Response({'error': 'Order cannot be confirmed'}, status=400)
        
        order.status = 'vendor_confirmed'
        order.vendor_confirmed_at = timezone.now()
        order.save()
        
        # Find available rider (simple round-robin)
        available_rider = RiderProfile.objects.filter(
            is_online=True,
            user__is_approved=True
        ).first()
        
        if available_rider:
            order.rider = available_rider
            order.status = 'rider_assigned'
            order.rider_assigned_at = timezone.now()
            order.save()
        
        return Response({'status': 'confirmed'})
    
    @action(detail=True, methods=['post'])
    def mark_ready(self, request, pk=None):
        """Vendor marks order ready for pickup"""
        order = self.get_object()
        
        if order.status != 'rider_assigned':
            return Response({'error': 'Order not assigned to rider'}, status=400)
        
        order.status = 'ready_for_pickup'
        order.save()
        
        return Response({'status': 'ready'})

class RiderOrderViewSet(viewsets.ReadOnlyModelViewSet):
    """Orders assigned to rider"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if not hasattr(user, 'rider_profile'):
            return Order.objects.none()
        
        return Order.objects.filter(
            rider=user.rider_profile,
            status__in=['rider_assigned', 'picked_up']
        ).order_by('-created_at')
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get available deliveries for rider"""
        user = request.user
        if not hasattr(user, 'rider_profile'):
            return Response([])
        
        # Find orders that need riders (paid or vendor_confirmed)
        available_orders = Order.objects.filter(
            status__in=['paid', 'vendor_confirmed'],
            rider__isnull=True
        ).order_by('created_at')[:5]  # Limit to 5
        
        data = []
        for order in available_orders:
            data.append({
                'order_id': order.order_id,
                'vendor_name': order.vendor.business_name,
                'vendor_lat': order.vendor.latitude,
                'vendor_lng': order.vendor.longitude,
                'customer_lat': order.delivery_lat,
                'customer_lng': order.delivery_lng,
                'delivery_address': order.delivery_address,
                'delivery_fee': order.delivery_fee,
                'total': order.total
            })
        
        return Response(data)
    
    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        """Rider accepts delivery"""
        user = request.user
        if not hasattr(user, 'rider_profile'):
            return Response({'error': 'Rider profile required'}, status=400)
        
        order = self.get_object()
        
        if order.rider is not None:
            return Response({'error': 'Order already assigned'}, status=400)
        
        if order.status not in ['paid', 'vendor_confirmed']:
            return Response({'error': 'Order not available'}, status=400)
        
        order.rider = user.rider_profile
        order.status = 'rider_assigned'
        order.rider_assigned_at = timezone.now()
        order.save()
        
        return Response({'status': 'accepted'})
    
    @action(detail=True, methods=['post'])
    def picked_up(self, request, pk=None):
        """Rider picked up order"""
        order = self.get_object()
        
        if order.status != 'rider_assigned':
            return Response({'error': 'Order not assigned to you'}, status=400)
        
        order.status = 'picked_up'
        order.picked_up_at = timezone.now()
        order.save()
        
        return Response({'status': 'picked_up'})
    
    @action(detail=True, methods=['post'])
    def delivered(self, request, pk=None):
        """Rider delivered order"""
        user = request.user
        order = self.get_object()
        
        if order.status != 'picked_up':
            return Response({'error': 'Order not picked up'}, status=400)
        
        order.status = 'delivered'
        order.delivered_at = timezone.now()
        order.save()
        
        # Update rider stats
        rider = user.rider_profile
        rider.total_deliveries += 1
        rider.save()
        
        return Response({'status': 'delivered'})
    
    @action(detail=False, methods=['post'])
    def update_location(self, request):
        """Update rider's current location"""
        user = request.user
        if not hasattr(user, 'rider_profile'):
            return Response({'error': 'Rider profile required'}, status=400)
        
        lat = request.data.get('latitude')
        lng = request.data.get('longitude')
        
        if not lat or not lng:
            return Response({'error': 'Latitude and longitude required'}, status=400)
        
        rider = user.rider_profile
        rider.current_latitude = float(lat)
        rider.current_longitude = float(lng)
        rider.save()
        
        return Response({'status': 'location_updated'})