from django.db import models
from doctors.models import Doctor
from patients.models import Patient
from availability.models import Availability

class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='bookings')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='bookings')
    availability = models.OneToOneField(
        Availability,
        on_delete=models.CASCADE,
        related_name='booking'
    )
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING
    )
    idempotency_key = models.CharField(max_length=255, unique=True, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['doctor', 'patient']),
        ]

    def __str__(self):
        return f"Booking {self.id} - {self.status}"
