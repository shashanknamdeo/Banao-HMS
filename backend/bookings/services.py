from django.db import transaction
from availability.models import Availability
from shared.calendar import GoogleCalendarService
from shared.notifications import send_appointment_notification
from .models import Booking
import datetime

class BookingService:
    @staticmethod
    def create_booking(patient, doctor, availability_id, idempotency_key=None):
        """
        Creates a booking with transactional locking to prevent double-booking.
        """
        with transaction.atomic():
            # Lock the availability row to prevent race conditions during concurrent requests
            try:
                availability = Availability.objects.select_for_update().get(id=availability_id)
            except Availability.DoesNotExist:
                raise ValueError("Availability slot not found.")
            
            # Check if it's already booked
            if hasattr(availability, 'booking') and availability.booking.is_active:
                raise ValueError("This availability slot is already booked.")
            
            if not availability.is_active:
                raise ValueError("This availability slot is no longer active.")

            # Double check that the doctor matches
            if availability.doctor != doctor:
                raise ValueError("Availability slot does not belong to this doctor.")

            booking = Booking.objects.create(
                patient=patient,
                doctor=doctor,
                availability=availability,
                status=Booking.Status.PENDING,
                idempotency_key=idempotency_key
            )

            # 1. Google Calendar Integration
            try:
                # Use the new service with the doctor's user
                calendar_service = GoogleCalendarService(user=doctor.user)
                
                # Format start and end times to ISO with Asia/Kolkata timezone
                start_iso = calendar_service.format_datetime(availability.date, availability.start_time)
                end_iso = calendar_service.format_datetime(availability.date, availability.end_time)
                
                calendar_service.create_event(
                    summary=f"Appointment: {patient} with {doctor}",
                    start_time=start_iso,
                    end_time=end_iso,
                    attendees=[doctor.user.email, patient.user.email]
                )
            except Exception as e:
                # Log error but do NOT fail the booking
                print(f"Calendar Integration Failed (Non-Blocking): {e}")


            # 2. Email Notification
            try:
                send_appointment_notification(
                    recipient_email=patient.user.email,
                    context={
                        "doctor_name": str(doctor),
                        "appointment_date": str(availability.date),
                        "start_time": str(availability.start_time)
                    }
                )
            except Exception as e:
                print(f"Notification Trigger Failed: {e}")

            return booking
