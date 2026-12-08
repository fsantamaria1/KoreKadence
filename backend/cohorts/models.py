from django.db import models
from django.conf import settings

class Cohort(models.Model):
    class Status(models.TextChoices):
        UPCOMING = "upcoming", "Upcoming"
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"

    number = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=200, blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UPCOMING)

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return self.name or f"Cohort {self.number}"


class Participant(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="participant"
    )
    cohort = models.ForeignKey(Cohort, on_delete=models.PROTECT, related_name="participants")

    def __str__(self):
        return f"{self.user} in {self.cohort}"
