from rest_framework import serializers
from .models import Patient
from users.serializers import UserSerializer

class PatientSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Patient
        fields = ['id', 'user', 'age', 'gender', 'is_active']
        read_only_fields = ['id']
