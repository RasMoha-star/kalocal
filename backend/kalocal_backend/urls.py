from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from core.views import AuthViewSet, health_check
from orders.views import VendorViewSet, MenuViewSet, OrderViewSet, VendorOrderViewSet, RiderOrderViewSet

router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'vendors', VendorViewSet, basename='vendors')
router.register(r'menu', MenuViewSet, basename='menu')
router.register(r'orders', OrderViewSet, basename='orders')
router.register(r'vendor-orders', VendorOrderViewSet, basename='vendor-orders')
router.register(r'rider-orders', RiderOrderViewSet, basename='rider-orders')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/health/', health_check),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)