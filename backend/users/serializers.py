from rest_framework import serializers
from .models import User
from doctors.models import Doctor
from patients.models import Patient

class UserSerializer(serializers.ModelSerializer):
    doctor_profile_id = serializers.SerializerMethodField()
    patient_profile_id = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'role', 'first_name', 'last_name', 'google_email', 'google_connected', 'doctor_profile_id', 'patient_profile_id']
        read_only_fields = ['id']

    def get_doctor_profile_id(self, obj):
        try:
            return obj.doctor_profile.id
        except (AttributeError, User.doctor_profile.RelatedObjectDoesNotExist):
            return None

    def get_patient_profile_id(self, obj):
        try:
            return obj.patient_profile.id
        except (AttributeError, User.patient_profile.RelatedObjectDoesNotExist):
            return None

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'password', 'role', 'username']

    def create(self, validated_data):
        password = validated_data.pop('password')
        role = validated_data.get('role', User.Role.PATIENT)
        
        if not validated_data.get('username'):
            validated_data['username'] = validated_data['email']
        
        user = User(**validated_data)
        user.set_password(password)
        user.save()

        # Create the associated profile based on role
        if role == User.Role.DOCTOR:
            Doctor.objects.get_or_create(user=user, defaults={'specialization': 'General Medicine', 'experience': 0})
        elif role == User.Role.PATIENT:
            Patient.objects.get_or_create(user=user, defaults={'age': 0, 'gender': 'Not Specified'})
        
        # Trigger Welcome Email
        from shared.notifications import send_welcome_email
        send_welcome_email(user.email, user.username)
            
        return user
