from rest_framework import serializers
from .models import Booking
from doctors.serializers import DoctorSerializer
from patients.serializers import PatientSerializer
from availability.serializers import AvailabilitySerializer

class BookingSerializer(serializers.ModelSerializer):
    doctor_detail = DoctorSerializer(source='doctor', read_only=True)
    patient_detail = PatientSerializer(source='patient', read_only=True)
    availability_detail = AvailabilitySerializer(source='availability', read_only=True)
    
    class Meta:
        model = Booking
        fields = [
            'id', 'doctor', 'patient', 'availability', 
            'doctor_detail', 'patient_detail', 'availability_detail',
            'status', 'idempotency_key', 'created_at'
        ]
        read_only_fields = ['id', 'status', 'created_at']
