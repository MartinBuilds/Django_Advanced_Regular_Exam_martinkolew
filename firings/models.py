from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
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

    def save(self, *args, **kwargs):
        previous_status = None
        if self.pk:
            previous_status = (
                type(self).objects.filter(pk=self.pk).values_list('status', flat=True).first()
            )
        super().save(*args, **kwargs)
        finished = {self.Status.DONE, self.Status.CLOSED}
        if self.status in finished and previous_status not in finished:
            Job.objects.get_or_create(
                firing=self,
                kind=Job.Kind.FIRING_NOTICE,
                status=Job.Status.PENDING,
            )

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


class Job(models.Model):
    class Kind(models.TextChoices):
        FIRING_NOTICE = 'firing_notice', 'Firing notice'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        DONE = 'done', 'Done'
        FAILED = 'failed', 'Failed'

    kind = models.CharField(max_length=40, choices=Kind.choices)
    firing = models.ForeignKey(Firing, on_delete=models.CASCADE, related_name='jobs')
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True)

    class Meta:
        ordering = ['created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['firing', 'kind'],
                condition=Q(status='pending'),
                name='one_pending_job_per_firing',
            ),
        ]

    def __str__(self):
        return f'{self.get_kind_display()} for {self.firing_id}'


class Notification(models.Model):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    firing = models.ForeignKey(Firing, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['recipient', 'firing'],
                name='one_notice_per_member_per_firing',
            ),
        ]

    def __str__(self):
        return f'Notice for {self.recipient_id} about firing {self.firing_id}'