from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models


class User(AbstractUser):
    phone = models.CharField(
        max_length=16,
        blank=True,
        validators=[
            RegexValidator(
                regex=r'^\+?[0-9]{8,15}$',
                message='Enter 8 to 15 digits. A leading + is allowed.',
            )
        ],
        help_text='Optional. Digits only, with an optional leading +.',
    )
    bio = models.TextField(
        blank=True,
        help_text='A short note other members can read.',
    )
    membership_started = models.DateField(
        null=True,
        blank=True,
        help_text='The day this person joined the studio.',
    )

    class Meta:
        ordering = ['username']

    def __str__(self):
        full_name = self.get_full_name()
        if full_name:
            return full_name
        return self.username