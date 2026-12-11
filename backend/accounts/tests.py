from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from .models import User


# Rules on the model and database. These keep working even if the admin changes.
class UserModelTests(TestCase):
    def test_email_and_names_are_required(self):
        user = User(username="jane")
        # full_clean() runs the same field checks a form would run.
        with self.assertRaises(ValidationError) as error:
            user.full_clean()
        for field in ("email", "first_name", "last_name"):
            self.assertIn(field, error.exception.message_dict)

    def test_email_must_be_unique(self):
        User.objects.create_user(
            username="jane", email="jane@gmail.com", first_name="Jane", last_name="Doe"
        )
        # The database itself rejects the duplicate, not just the admin form.
        with self.assertRaises(IntegrityError):
            User.objects.create_user(
                username="jane2", email="jane@gmail.com", first_name="Jane", last_name="Roe"
            )


# Integration test: goes through the real admin "Add user" page,
# because lowercasing happens in User.clean(), which only forms call.
class UserAdminTests(TestCase):
    def setUp(self):
        admin = User.objects.create_superuser(
            username="admin", email="admin@gmail.com", first_name="Ada", last_name="Admin"
        )
        # Logs in without a password, since we're not testing login here.
        self.client.force_login(admin)

    def test_email_is_saved_in_lowercase(self):
        response = self.client.post(reverse("admin:accounts_user_add"), {
            "username": "jane",
            "email": "Jane@Gmail.com",
            "first_name": "Jane",
            "last_name": "Doe",
            "usable_password": "true",
            # Must pass Django's password rules (length, not too common, etc.).
            "password1": "a-Strong-pass-9481",
            "password2": "a-Strong-pass-9481",
        })
        # 302 = saved and redirected. 200 would mean the form showed errors.
        self.assertEqual(response.status_code, 302)
        self.assertEqual(User.objects.get(username="jane").email, "jane@gmail.com")
