from datetime import datetime, time
from django.db.models import Q
from .models import Availability

class AvailabilityService:
    @staticmethod
    def check_overlap(doctor, date, start_time, end_time):
        """
        Returns True if there is an overlap with existing slots for the doctor on the same day.
        Calculation: (StartA < EndB) and (EndA > StartB)
        """
        overlaps = Availability.objects.filter(
            doctor=doctor,
            date=date,
            is_active=True
        ).filter(
            Q(start_time__lt=end_time, end_time__gt=start_time)
        ).exists()
        return overlaps

    @staticmethod
    def create_availability(doctor, date, start_time, end_time):
        """
        Creates an availability slot after ensuring no overlaps.
        """
        if AvailabilityService.check_overlap(doctor, date, start_time, end_time):
            raise ValueError("Time slot overlaps with an existing availability.")
        
        return Availability.objects.create(
            doctor=doctor,
            date=date,
            start_time=start_time,
            end_time=end_time
        )
