from django.db import models
from django.conf import settings

class Cohort(models.Model):
    class Status(models.TextChoices):
        UPCOMING = "upcoming", "Upcoming"
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"

    # Cohorts are identified by number (Cohort 1, Cohort 2, ...).
    number = models.PositiveIntegerField(unique=True)
    # Optional, so cohorts can be given names later.
    name = models.CharField(max_length=200, blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UPCOMING)

    class Meta:
        ordering = ["number"]

    # Show the name if there is one, otherwise "Cohort N".
    def __str__(self):
        return self.name or f"Cohort {self.number}"


class Participant(models.Model):
    # OneToOneField (not ForeignKey): a person can be a participant in only
    # one cohort, and the database enforces it.
    # settings.AUTH_USER_MODEL instead of importing User: Django's recommended
    # way to refer to the user model from other apps.
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="participant"
    )
    # PROTECT: a cohort that still has participants can't be deleted,
    # so participants aren't lost by accident.
    cohort = models.ForeignKey(Cohort, on_delete=models.PROTECT, related_name="participants")

    def __str__(self):
        return f"{self.user} in {self.cohort}"
