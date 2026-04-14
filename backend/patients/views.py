from rest_framework import viewsets, permissions
from .models import Patient
from .serializers import PatientSerializer
from rest_framework.decorators import action
from shared.responses import success_response
from bookings.serializers import BookingSerializer

class PatientViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows patients to be viewed.
    """
    queryset = Patient.objects.filter(is_active=True)
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data)

    @action(detail=False, methods=['GET'], url_path='dashboard')
    def dashboard(self, request):
        """
        Provides patient-specific dashboard data (their own appointments).
        """
        try:
            patient = request.user.patient_profile
            bookings = patient.bookings.filter(is_active=True).order_by('-created_at')
            return success_response(data=BookingSerializer(bookings, many=True).data)
        except AttributeError:
            return success_response(data=[], message="Patient profile not found")
