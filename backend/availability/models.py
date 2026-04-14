from django.db import models
from doctors.models import Doctor

class Availability(models.Model):
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='availabilities'
    )
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Availabilities"
        indexes = [
            models.Index(fields=['doctor', 'date']),
        ]

    def __str__(self):
        return f"{self.doctor} - {self.date} ({self.start_time}-{self.end_time})"
