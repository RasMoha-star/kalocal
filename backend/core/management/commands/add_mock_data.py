from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import VendorProfile, Category, MenuItem, CustomerProfile
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Adds mock data for testing the KaLocal app'

    def handle(self, *args, **kwargs):
        self.stdout.write('Adding mock data...')
        
        # Create categories
        categories = [
            {'name': 'Nyama Choma', 'icon': '🍖'},
            {'name': 'Pilau', 'icon': '🍚'},
            {'name': 'Chips', 'icon': '🍟'},
            {'name': 'Burgers', 'icon': '🍔'},
            {'name': 'Pizza', 'icon': '🍕'},
            {'name': 'Sodas', 'icon': '🥤'},
            {'name': 'Chapati', 'icon': '🫓'},
            {'name': 'Samosa', 'icon': '🥟'},
        ]
        
        category_objects = {}
        for cat in categories:
            obj, created = Category.objects.get_or_create(
                name=cat['name'],
                defaults={'icon': cat['icon']}
            )
            category_objects[cat['name']] = obj
            if created:
                self.stdout.write(f"  Created category: {cat['name']}")
        
        # Create vendor users and profiles
        vendors_data = [
            {
                'phone': '0711111111',
                'business_name': 'Kibandaski Joe\'s',
                'owner': 'Joe Mwangi',
                'lat': -0.2833,
                'lng': 36.0667,
                'address': 'Near Menengai High School',
                'open': True,
            },
            {
                'phone': '0722222222',
                'business_name': 'Mama Mboga Catering',
                'owner': 'Mama Jane',
                'lat': -0.2850,
                'lng': 36.0650,
                'address': 'Opposite Menengai Market',
                'open': True,
            },
            {
                'phone': '0733333333',
                'business_name': 'Menengai Roasters',
                'owner': 'John Kimani',
                'lat': -0.2820,
                'lng': 36.0680,
                'address': 'Menengai View Estate',
                'open': True,
            },
            {
                'phone': '0744444444',
                'business_name': 'Fast Food Point',
                'owner': 'Sarah Wanjiku',
                'lat': -0.2845,
                'lng': 36.0675,
                'address': 'Near Total Petrol Station',
                'open': True,
            },
            {
                'phone': '0755555555',
                'business_name': 'Tasty Bites Hotel',
                'owner': 'David Omondi',
                'lat': -0.2838,
                'lng': 36.0660,
                'address': 'Menengai Shopping Center',
                'open': False,  # Closed for testing
            },
        ]
        
        vendors = []
        for v in vendors_data:
            # Create user
            user, created = User.objects.get_or_create(
                phone_number=v['phone'],
                defaults={
                    'username': v['phone'],
                    'role': 'vendor',
                    'is_approved': True,
                }
            )
            
            # Create vendor profile
            vendor, created = VendorProfile.objects.get_or_create(
                user=user,
                defaults={
                    'business_name': v['business_name'],
                    'owner_name': v['owner'],
                    'business_phone': v['phone'],
                    'latitude': v['lat'],
                    'longitude': v['lng'],
                    'full_address': v['address'],
                    'permit_photo': 'test.jpg',  # Placeholder
                    'is_open': v['open'],
                }
            )
            vendors.append(vendor)
            if created:
                self.stdout.write(f"  Created vendor: {v['business_name']}")
        
        # Create menu items for each vendor
        menu_items = [
            # Kibandaski Joe's
            {
                'vendor': 'Kibandaski Joe\'s',
                'name': 'Nyama Choma (1/4 kg)',
                'description': 'Grilled meat with kachumbari',
                'price': 350,
                'category': 'Nyama Choma',
            },
            {
                'vendor': 'Kibandaski Joe\'s',
                'name': 'Pilau Beef',
                'description': 'Spiced rice with beef stew',
                'price': 250,
                'category': 'Pilau',
            },
            {
                'vendor': 'Kibandaski Joe\'s',
                'name': 'Chips Sausage',
                'description': 'Hot chips with sausage',
                'price': 200,
                'category': 'Chips',
            },
            {
                'vendor': 'Kibandaski Joe\'s',
                'name': 'Coca Cola',
                'description': '500ml bottle',
                'price': 70,
                'category': 'Sodas',
            },
            
            # Mama Mboga Catering
            {
                'vendor': 'Mama Mboga Catering',
                'name': 'Ugali Sukuma Wiki',
                'description': 'Traditional meal with vegetables',
                'price': 150,
                'category': 'Nyama Choma',
            },
            {
                'vendor': 'Mama Mboga Catering',
                'name': 'Githeri',
                'description': 'Maize and beans mix',
                'price': 120,
                'category': 'Pilau',
            },
            {
                'vendor': 'Mama Mboga Catering',
                'name': 'Chapati Beans',
                'description': '2 chapati with beans stew',
                'price': 180,
                'category': 'Chapati',
            },
            
            # Menengai Roasters
            {
                'vendor': 'Menengai Roasters',
                'name': 'Whole Chicken',
                'description': 'Roasted chicken with chips',
                'price': 650,
                'category': 'Nyama Choma',
            },
            {
                'vendor': 'Menengai Roasters',
                'name': 'Beef Burger',
                'description': 'With lettuce and cheese',
                'price': 320,
                'category': 'Burgers',
            },
            {
                'vendor': 'Menengai Roasters',
                'name': 'Chicken Burger',
                'description': 'Crispy chicken fillet',
                'price': 300,
                'category': 'Burgers',
            },
            {
                'vendor': 'Menengai Roasters',
                'name': 'Fanta Orange',
                'description': '500ml bottle',
                'price': 70,
                'category': 'Sodas',
            },
            
            # Fast Food Point
            {
                'vendor': 'Fast Food Point',
                'name': 'Pizza Margherita',
                'description': 'Medium size',
                'price': 550,
                'category': 'Pizza',
            },
            {
                'vendor': 'Fast Food Point',
                'name': 'Pizza Chicken Tikka',
                'description': 'Medium size',
                'price': 650,
                'category': 'Pizza',
            },
            {
                'vendor': 'Fast Food Point',
                'name': 'Chips Masala',
                'description': 'Spicy chips',
                'price': 180,
                'category': 'Chips',
            },
            {
                'vendor': 'Fast Food Point',
                'name': 'Samosa (3 pcs)',
                'description': 'Beef samosas',
                'price': 150,
                'category': 'Samosa',
            },
        ]
        
        for item in menu_items:
            vendor = VendorProfile.objects.get(business_name=item['vendor'])
            category = category_objects.get(item['category'])
            
            menu_item, created = MenuItem.objects.get_or_create(
                vendor=vendor,
                name=item['name'],
                defaults={
                    'description': item['description'],
                    'price': item['price'],
                    'category': category,
                    'is_available': True,
                    'preparation_time_minutes': random.randint(10, 25),
                }
            )
            if created:
                self.stdout.write(f"  Created menu item: {item['name']} @ {item['vendor']}")
        
        # Create a test customer
        customer_phone = '0768650261'
        customer_user, created = User.objects.get_or_create(
            phone_number=customer_phone,
            defaults={
                'username': customer_phone,
                'role': 'customer',
                'is_approved': True,
            }
        )
        
        if created:
            CustomerProfile.objects.create(
                user=customer_user,
                full_name='Test Customer',
                default_latitude=-0.2833,
                default_longitude=36.0667,
                default_address_text='Menengai Area',
                landmark='Near the stage',
            )
            self.stdout.write(f"  Created test customer: {customer_phone}")
        
        self.stdout.write(self.style.SUCCESS('✅ Successfully added all mock data!'))