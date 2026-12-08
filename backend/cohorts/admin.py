from django.contrib import admin
from .models import Cohort, Participant


class ParticipantInline(admin.TabularInline):
    model = Participant
    extra = 1
    autocomplete_fields = ["user"]


@admin.register(Cohort)
class CohortAdmin(admin.ModelAdmin):
    list_display = ("number", "name", "start_date", "end_date", "status")
    list_filter = ("status",)
    inlines = [ParticipantInline]
