from rest_framework import views, status, permissions
from shared.responses import success_response, error_response
from .models import Booking
from .serializers import BookingSerializer
from .services import BookingService
from shared.authentication import CsrfExemptSessionAuthentication

class BookingListCreateView(views.APIView):
    """
    List bookings or Create a new one with idempotency support.
    """
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]
    def get(self, request):
        user = request.user
        if hasattr(user, 'role') and user.role == 'DOCTOR':
            queryset = Booking.objects.filter(doctor=user.doctor_profile, is_active=True)
        elif hasattr(user, 'role') and user.role == 'PATIENT':
            queryset = Booking.objects.filter(patient=user.patient_profile, is_active=True)
        else:
            return error_response(message="Invalid role access.", status_code=status.HTTP_403_FORBIDDEN)
            
        serializer = BookingSerializer(queryset, many=True)
        return success_response(data=serializer.data)

    def post(self, request):
        if not hasattr(request.user, 'role') or request.user.role != 'PATIENT':
            return error_response(message="Only patients can book appointments.", status_code=status.HTTP_403_FORBIDDEN)


        idempotency_key = request.headers.get('X-Idempotency-Key')
        if not idempotency_key:
            return error_response(
                message="X-Idempotency-Key header is required.",
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        # Try to automatically assign the patient profile from the logged-in user
        data = request.data.copy()
        data['patient'] = request.user.patient_profile.id

        # Check if booking already exists with this idempotency key
        existing = Booking.objects.filter(idempotency_key=idempotency_key).first()
        if existing:
            return success_response(
                data=BookingSerializer(existing).data,
                message="Returned existing booking (Idempotent)"
            )

        serializer = BookingSerializer(data=data)
        if serializer.is_valid():
            try:
                booking = BookingService.create_booking(
                    patient=serializer.validated_data['patient'],
                    doctor=serializer.validated_data['doctor'],
                    availability_id=serializer.validated_data['availability'].id,
                    idempotency_key=idempotency_key
                )
                return success_response(
                    data=BookingSerializer(booking).data,
                    message="Booking confirmed",
                    status_code=status.HTTP_201_CREATED
                )
            except ValueError as e:
                return error_response(message=str(e))
        return error_response(data=serializer.errors)

