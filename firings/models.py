from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone

from pieces.models import Piece
from workshop.models import Equipment


class Firing(models.Model):
    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        CLOSED = 'closed', 'Closed'
        DONE = 'done', 'Done'
        CANCELLED = 'cancelled', 'Cancelled'

    kiln = models.ForeignKey(
        Equipment,
        on_delete=models.PROTECT,
        related_name='firings',
        limit_choices_to={'kind': Equipment.Kind.KILN},
    )
    lead = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='led_firings',
    )
    pieces = models.ManyToManyField(
        Piece,
        through='FiringBooking',
        related_name='firings',
        blank=True,
    )
    scheduled_for = models.DateTimeField()
    temperature = models.PositiveIntegerField(help_text='Target temperature in °C.')
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OPEN)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['scheduled_for']
        indexes = [
            models.Index(fields=['status', 'scheduled_for']),
        ]
        permissions = [
            ('book_firing', 'Can book a piece into a firing'),
        ]

    def __str__(self):
        return f'{self.kiln.name} on {self.scheduled_for:%d %b %Y %H:%M}'

    def get_absolute_url(self):
        return reverse('firing_detail', kwargs={'pk': self.pk})

    def accepts_bookings(self):
        return self.status == self.Status.OPEN and self.scheduled_for > timezone.now()

    def clean(self):
        super().clean()
        errors = {}
        if self.kiln_id and self.kiln.kind != Equipment.Kind.KILN:
            errors['kiln'] = 'Choose a kiln.'
        if (
            self.kiln_id
            and self.temperature
            and self.kiln.max_temperature
            and self.temperature > self.kiln.max_temperature
        ):
            errors['temperature'] = f'This kiln stops at {self.kiln.max_temperature} °C.'
        if errors:
            raise ValidationError(errors)


class FiringBooking(models.Model):
    firing = models.ForeignKey(Firing, on_delete=models.CASCADE, related_name='bookings')
    piece = models.ForeignKey(Piece, on_delete=models.CASCADE, related_name='bookings')
    booked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='bookings',
    )
    booked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['firing', 'piece'],
                name='one_booking_per_piece_per_firing',
            ),
        ]
        ordering = ['booked_at']

    def __str__(self):
        return f'{self.piece} in {self.firing}'

    def get_absolute_url(self):
        return self.firing.get_absolute_url()