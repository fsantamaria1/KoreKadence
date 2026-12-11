from datetime import date

from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.db.models import ProtectedError
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Cohort, Participant

User = get_user_model()


# Small helpers so each test only spells out what it's actually checking.
def make_user(username):
    return User.objects.create_user(
        username=username,
        email=f"{username}@gmail.com",
        first_name=username.title(),
        last_name="Test",
    )


def make_cohort(number, name=""):
    return Cohort.objects.create(
        number=number, name=name, start_date=date(2027, 1, 1), end_date=date(2027, 6, 30)
    )


class CohortModelTests(TestCase):
    def test_shows_number_when_no_name(self):
        self.assertEqual(str(make_cohort(1)), "Cohort 1")

    def test_shows_name_when_set(self):
        self.assertEqual(str(make_cohort(2, name="Spring Leaders")), "Spring Leaders")

    def test_cohort_with_participants_cannot_be_deleted(self):
        cohort = make_cohort(1)
        Participant.objects.create(user=make_user("jane"), cohort=cohort)
        # on_delete=PROTECT on Participant.cohort blocks this.
        with self.assertRaises(ProtectedError):
            cohort.delete()


class ParticipantModelTests(TestCase):
    def test_person_can_be_in_only_one_cohort(self):
        user = make_user("jane")
        Participant.objects.create(user=user, cohort=make_cohort(1))
        # OneToOneField on Participant.user: the database rejects a second one.
        with self.assertRaises(IntegrityError):
            Participant.objects.create(user=user, cohort=make_cohort(2))


# Tests run with DEBUG=False, where WhiteNoise's storage needs the file list
# that `collectstatic` creates. Locally, the folder mount in docker-compose.yml
# hides it, so loading a full admin page (with its CSS) would fail.
# Plain storage doesn't need the list. Only affects these tests.
@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
# Integration tests for the participant search box (UserAdmin.get_search_results).
class ParticipantSearchTests(TestCase):
    def setUp(self):
        admin = User.objects.create_superuser(
            username="admin", email="admin@gmail.com", first_name="Ada", last_name="Admin"
        )
        self.client.force_login(admin)
        self.participant = make_user("jane")
        self.free_user = make_user("john")
        Participant.objects.create(user=self.participant, cohort=make_cohort(1))

    def test_participant_search_hides_existing_participants(self):
        # Same request the search box sends from the cohort page.
        response = self.client.get(reverse("admin:autocomplete"), {
            "term": "",
            "app_label": "cohorts",
            "model_name": "participant",
            "field_name": "user",
        })
        self.assertEqual(response.status_code, 200)
        ids = {int(result["id"]) for result in response.json()["results"]}
        self.assertIn(self.free_user.id, ids)
        self.assertNotIn(self.participant.id, ids)

    def test_other_user_searches_are_not_affected(self):
        # The normal Users list search should still show participants.
        response = self.client.get(reverse("admin:accounts_user_changelist"), {"q": "Test"})
        self.assertIn(self.participant, list(response.context["cl"].result_list))
