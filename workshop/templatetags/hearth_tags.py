from django import template
from django.utils import timezone

from firings.models import Firing
from pieces.models import ClayBody, Glaze, Piece
from workshop.models import Studio

register = template.Library()


@register.filter
def celsius(value):
    if value is None:
        return ''
    return f'{value} °C'


def _labelled(number, singular, plural):
    label = singular if number == 1 else plural
    return f'{number} {label}'


@register.simple_tag
def catalogue_counts():
    open_firings = Firing.objects.filter(
        status=Firing.Status.OPEN,
        scheduled_for__gt=timezone.now(),
    ).count()
    parts = (
        _labelled(Studio.objects.count(), 'studio', 'studios'),
        _labelled(ClayBody.objects.count(), 'clay', 'clays'),
        _labelled(Glaze.objects.count(), 'glaze', 'glazes'),
        _labelled(Piece.objects.published().count(), 'published piece', 'published pieces'),
        _labelled(open_firings, 'open firing', 'open firings'),
    )
    return ' · '.join(parts)