import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from users.models import User
from doctors.models import Doctor
from patients.models import Patient
from availability.models import Availability
from bookings.services import BookingService
from bookings.models import Booking

def run_verify_booking():
    print("--- HMS Booking Logic Verification ---")
    
    # 1. Identify Test Participants
    try:
        doctor = Doctor.objects.get(user__email='doctor1@gmail.com')
        patient = Patient.objects.get(user__email='shashank@gmail.com')
        availability = Availability.objects.filter(doctor=doctor, is_active=True).first()
        
        if not availability:
            print("FAIL: No active availability slot found for doctor1@gmail.com")
            return

        print(f"Testing Booking: Patient({patient.user.email}) -> Doctor({doctor.user.email}) for Slot({availability.id})")
        
        # 2. Attempt Booking via Service
        try:
            booking = BookingService.create_booking(
                patient=patient,
                doctor=doctor,
                availability_id=availability.id,
                idempotency_key="test_key_" + str(availability.id)
            )
            print(f"PASS: Successfully created booking (ID: {booking.id})")
        except ValueError as e:
            print(f"FAIL: Logic Error: {e}")
        except Exception as e:
            print(f"FAIL: Unexpected Error: {type(e).__name__} - {e}")

    except Exception as e:
        print(f"FAIL: Data Setup Error: {e}")

    print("\n--- Booking Verification Complete ---")

if __name__ == "__main__":
    run_verify_booking()
