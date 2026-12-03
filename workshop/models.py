from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse

from hearth.slugs import SluggedModel


class Studio(SluggedModel):
    name = models.CharField(max_length=120, unique=True)
    address = models.CharField(max_length=200)
    description = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='studios',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('studio_detail', kwargs={'slug': self.slug})


class Equipment(models.Model):
    class Kind(models.TextChoices):
        KILN = 'kiln', 'Kiln'
        WHEEL = 'wheel', 'Wheel'
        SLAB = 'slab', 'Slab roller'
        OTHER = 'other', 'Other'

    studio = models.ForeignKey(Studio, on_delete=models.PROTECT, related_name='equipment')
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='equipment',
    )
    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=16, choices=Kind.choices)
    max_temperature = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Required for a kiln. Leave empty for other tools.',
    )
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['studio', 'name']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(max_temperature__isnull=True) | models.Q(max_temperature__gt=0),
                name='equipment_max_temperature_positive',
            ),
        ]

    def __str__(self):
        return f'{self.name} ({self.get_kind_display()})'

    def get_absolute_url(self):
        return self.studio.get_absolute_url()

    def clean(self):
        super().clean()
        if self.kind == self.Kind.KILN and not self.max_temperature:
            raise ValidationError({'max_temperature': 'A kiln needs a maximum temperature.'})
        if self.kind != self.Kind.KILN and self.max_temperature:
            raise ValidationError({'max_temperature': 'Only a kiln has a firing temperature.'})