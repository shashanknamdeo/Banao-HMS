from django.urls import path, include
from rest_framework.routers import SimpleRouter
from .views import AvailabilityViewSet

router = SimpleRouter()
router.register(r'', AvailabilityViewSet, basename='availability')

urlpatterns = [
    path('', include(router.urls)),
]