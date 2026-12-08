from django.contrib.auth.models import AbstractUser
from django.db import models

# Custom user model
class User(AbstractUser):
    email = models.EmailField(
        "email address",
        unique=True,
        help_text="Please use a personal email. Work and school (.edu) emails are not allowed.",
    )
    # Redefined only to make them required (Django's defaults allow blanks).
    first_name = models.CharField("first name", max_length=150)
    last_name = models.CharField("last name", max_length=150)

    # Fields `createsuperuser` asks for, on top of username and password.
    REQUIRED_FIELDS = ["email", "first_name", "last_name"]

    # Lowercase the email
    # Note: clean() runs through forms (like the admin panel), not on a plain .save().
    def clean(self):
        super().clean()
        self.email = self.email.lower()

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
