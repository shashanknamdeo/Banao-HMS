import os
import django
import datetime
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from availability.models import Availability
from availability.services import AvailabilityService
from bookings.services import BookingService
from users.models import User
from doctors.models import Doctor
from patients.models import Patient

def run_tests():
    print("--- HMS Logic Verification (Post-Alignment) ---")
    
    # 1. Setup Test Data
    print("[1/3] Setting up test data...")
    User.objects.all().delete()
    
    doc_user = User.objects.create_user(
        username='doc1', 
        password='password123', 
        role='DOCTOR',
        google_email='dr.doc1@gmail.com'
    )
    doctor = Doctor.objects.create(
        user=doc_user, 
        specialization='Cardiology',
        experience=10
    )
    
    pat_user = User.objects.create_user(
        username='pat1', 
        password='password123', 
        role='PATIENT'
    )
    patient = Patient.objects.create(
        user=pat_user,
        age=30,
        gender='Male'
    )
    
    test_date = datetime.date.today()
    
    # 2. Test Availability Overlap
    print("[2/3] Testing Overlap validation...")
    # Create valid slot
    AvailabilityService.create_availability(doctor, test_date, datetime.time(10, 0), datetime.time(11, 0))
    
    # Try overlapping slot (10:30 to 11:30)
    try:
        AvailabilityService.create_availability(doctor, test_date, datetime.time(10, 30), datetime.time(11, 30))
        print("ALERT: Overlap check FAILED (allowed overlapping slots)")
    except ValueError as e:
        print(f"PASS: Correctly rejected overlap: {str(e)}")

    # 3. Test Booking Flow & Race Condition protection
    print("[3/3] Testing Booking process...")
    avail = Availability.objects.filter(doctor=doctor, date=test_date).first()
    
    # First booking
    try:
        booking = BookingService.create_booking(patient, doctor, avail.id)
        print(f"PASS: First booking successful. Status: {booking.status}")
    except Exception as e:
        print(f"FAIL: First booking failed: {e}")

    # Second booking (should fail due to existing booking for same availability)
    try:
        BookingService.create_booking(patient, doctor, avail.id)
        print("ALERT: Double booking check FAILED (allowed two people to book one slot)")
    except ValueError as e:
        print(f"PASS: Correctly rejected double-booking: {str(e)}")

    print("\n--- Verification Complete ---")

if __name__ == "__main__":
    run_tests()
