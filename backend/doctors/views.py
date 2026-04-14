from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from .models import Doctor
from .serializers import DoctorSerializer
from shared.responses import success_response
from bookings.serializers import BookingSerializer

class DoctorViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows doctors to be viewed and provides dashboard stats.
    """
    queryset = Doctor.objects.filter(is_active=True)
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data)

    @action(detail=False, methods=['GET'], url_path='dashboard', permission_classes=[permissions.IsAuthenticated])
    def dashboard(self, request):
        """
        Provides doctor-specific dashboard data (their own appointments).
        """
        try:
            doctor = request.user.doctor_profile
            bookings = doctor.bookings.filter(is_active=True).order_by('-created_at')
            return success_response(data=BookingSerializer(bookings, many=True).data)
        except AttributeError:
            return success_response(data=[], message="Doctor profile not found")
