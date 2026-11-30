from django.db import models
from django.utils.text import slugify


class SluggedModel(models.Model):
    slug = models.SlugField(max_length=140, unique=True, blank=True)

    class Meta:
        abstract = True

    def slug_source(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.slug_source())[:120] or 'item'
            candidate = base
            number = 2
            model = type(self)
            while model.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f'{base}-{number}'
                number += 1
            self.slug = candidate
        super().save(*args, **kwargs)