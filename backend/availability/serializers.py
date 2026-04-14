from rest_framework import serializers
from .models import Availability
from doctors.serializers import DoctorSerializer

class AvailabilitySerializer(serializers.ModelSerializer):
    doctor_detail = DoctorSerializer(source='doctor', read_only=True)
    
    class Meta:
        model = Availability
        fields = ['id', 'doctor', 'doctor_detail', 'date', 'start_time', 'end_time', 'is_active']
        read_only_fields = ['id']
