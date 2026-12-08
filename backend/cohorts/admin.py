from django.contrib import admin
from .models import Cohort, Participant

# Participants are added from inside each cohort's page, so there's
# no separate Participant page in the admin.
class ParticipantInline(admin.TabularInline):
    model = Participant
     # Show one empty row for adding a participant.
    extra = 1
    # Search box instead of a dropdown of every user.
    # Needs search_fields on the User admin (Django's UserAdmin has them).
    autocomplete_fields = ["user"]


@admin.register(Cohort)
class CohortAdmin(admin.ModelAdmin):
    list_display = ("number", "name", "start_date", "end_date", "status")
    list_filter = ("status",)
    inlines = [ParticipantInline]
