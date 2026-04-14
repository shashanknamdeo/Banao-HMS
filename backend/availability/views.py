from rest_framework import viewsets, status, permissions
from shared.responses import success_response, error_response
from .models import Availability
from .serializers import AvailabilitySerializer
from .services import AvailabilityService
from shared.authentication import CsrfExemptSessionAuthentication
from django.utils import timezone

class AvailabilityViewSet(viewsets.ModelViewSet):
    """
    ModelViewSet for Availabilities, supporting List, Create, Update, and Delete.
    Includes overlap validation in the create/update process.
    """
    queryset = Availability.objects.filter(is_active=True)
    serializer_class = AvailabilitySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data)

    def get_queryset(self):
        user = self.request.user
        today = timezone.now().date()
        
        # Base filter: active and future
        queryset = Availability.objects.filter(is_active=True, date__gte=today)

        # ROLE LOGIC:
        if hasattr(user, 'role') and user.role == 'DOCTOR':
            # Doctors manage their own slots (including booked ones)
            return queryset.filter(doctor=user.doctor_profile)
        
        # Patients/Public: only see available (unbooked) slots
        doctor_id = self.request.query_params.get('doctor_id')
        queryset = queryset.filter(booking__isnull=True)
        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)
        return queryset

    def create(self, request, *args, **kwargs):
        if not hasattr(request.user, 'role') or request.user.role != 'DOCTOR':
            return error_response(message="Only doctors can create availability slots.", status_code=status.HTTP_403_FORBIDDEN)
            
        # Try to automatically assign the doctor profile from the logged-in user
        data = request.data.copy()
        data['doctor'] = request.user.doctor_profile.id
            
        serializer = self.get_serializer(data=data)
        if serializer.is_valid():
            try:
                availability = AvailabilityService.create_availability(
                    doctor=serializer.validated_data['doctor'],
                    date=serializer.validated_data['date'],
                    start_time=serializer.validated_data['start_time'],
                    end_time=serializer.validated_data['end_time']
                )
                return success_response(
                    data=AvailabilitySerializer(availability).data,
                    status_code=status.HTTP_201_CREATED
                )
            except ValueError as e:
                return error_response(message=str(e))
        return error_response(data=serializer.errors)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if not hasattr(request.user, 'role') or request.user.role != 'DOCTOR' or instance.doctor != request.user.doctor_profile:
            return error_response(message="You can only delete your own slots.", status_code=status.HTTP_403_FORBIDDEN)
            
        instance.is_active = False # Soft delete
        instance.save()
        return success_response(message="Slot deleted successfully")
