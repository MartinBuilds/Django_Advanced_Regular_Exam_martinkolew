from django.conf import settings
from django.core.validators import FileExtensionValidator, MinLengthValidator
from django.db import models
from django.urls import reverse

from hearth.slugs import SluggedModel
from workshop.models import Studio


class ClayBody(SluggedModel):
    name = models.CharField(max_length=120, unique=True)
    cone = models.CharField(max_length=40, help_text='For example: cone 6.')
    description = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='clays',
    )

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'clay bodies'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('clay_detail', kwargs={'slug': self.slug})


class Glaze(SluggedModel):
    class Finish(models.TextChoices):
        GLOSS = 'gloss', 'Gloss'
        SATIN = 'satin', 'Satin'
        MATTE = 'matte', 'Matte'

    name = models.CharField(max_length=120, unique=True)
    color = models.CharField(max_length=40)
    finish = models.CharField(max_length=16, choices=Finish.choices)
    food_safe = models.BooleanField(default=False)
    description = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='glazes',
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('glaze_detail', kwargs={'slug': self.slug})


class PieceQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status=Piece.Status.PUBLISHED)


class Piece(SluggedModel):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PUBLISHED = 'published', 'Published'

    title = models.CharField(max_length=140, validators=[MinLengthValidator(3)])
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='pieces',
    )
    studio = models.ForeignKey(Studio, on_delete=models.PROTECT, related_name='pieces')
    clay = models.ForeignKey(ClayBody, on_delete=models.PROTECT, related_name='pieces')
    glazes = models.ManyToManyField(Glaze, blank=True, related_name='pieces')
    notes = models.TextField(blank=True)
    photo = models.ImageField(
        upload_to='pieces/',
        blank=True,
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = PieceQuerySet.as_manager()

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
        ]
        permissions = [
            ('publish_piece', 'Can publish a piece in the gallery'),
        ]

    def __str__(self):
        return self.title

    def slug_source(self):
        return self.title

    def get_absolute_url(self):
        return reverse('piece_detail', kwargs={'slug': self.slug})

    def can_edit(self, user):
        return user.is_authenticated and user.id == self.owner_id