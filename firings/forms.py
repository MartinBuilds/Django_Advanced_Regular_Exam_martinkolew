from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone

from firings.models import Firing, FiringBooking
from hearth.forms import HearthFormMixin
from pieces.models import Piece
from workshop.models import Equipment


class FiringForm(HearthFormMixin, forms.ModelForm):
    lead_display = forms.CharField(
        label='Lead',
        required=False,
        disabled=True,
        help_text='The steward who leads this firing. This cannot be changed.',
    )
    placeholders = {
        'notes': 'Cone 6, oxidation.',
    }

    class Meta:
        model = Firing
        fields = ('kiln', 'scheduled_for', 'temperature', 'status', 'notes')
        labels = {
            'scheduled_for': 'When',
            'temperature': 'Temperature (°C)',
        }
        widgets = {
            'scheduled_for': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }
        help_texts = {
            'scheduled_for': 'An open firing has to be in the future.',
            'kiln': 'Only kilns that are in use.',
            'status': 'Open firings accept bookings until they start.',
        }
        error_messages = {
            'kiln': {'required': 'Choose a kiln.'},
            'scheduled_for': {'required': 'Choose a date and time.'},
            'temperature': {'required': 'Set the temperature.'},
            'status': {'required': 'Choose a status.'},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        kilns = Equipment.objects.filter(kind=Equipment.Kind.KILN, is_active=True)
        if self.instance.pk and self.instance.kiln_id:
            kilns = kilns | Equipment.objects.filter(pk=self.instance.kiln_id)
        self.fields['kiln'].queryset = kilns.distinct()
        self.fields['scheduled_for'].input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%dT%H:%M:%S']
        if self.instance.pk:
            person = self.instance.lead
            self.fields['lead_display'].initial = person.get_full_name() or person.username
        else:
            self.fields.pop('lead_display', None)

    def clean(self):
        cleaned = super().clean()
        when = cleaned.get('scheduled_for')
        status = cleaned.get('status')
        if status == Firing.Status.OPEN and when and when <= timezone.now():
            self.add_error('scheduled_for', 'An open firing has to be in the future.')
        return cleaned


class BookingForm(HearthFormMixin, forms.ModelForm):
    class Meta:
        model = FiringBooking
        fields = ('piece',)
        labels = {
            'piece': 'Your piece',
        }
        help_texts = {
            'piece': 'Only pieces you added can be booked.',
        }
        error_messages = {
            'piece': {'required': 'Choose one of your pieces.'},
        }

    def __init__(self, *args, firing, user, **kwargs):
        self.firing = firing
        self.user = user
        super().__init__(*args, **kwargs)
        self.fields['piece'].queryset = Piece.objects.filter(owner=user)
        self.fields['piece'].empty_label = 'Choose a piece'

    def clean(self):
        cleaned = super().clean()
        if not self.firing.accepts_bookings():
            raise ValidationError('This firing is not open for booking.')
        piece = cleaned.get('piece')
        if piece and piece.owner_id != self.user.id:
            self.add_error('piece', 'You can only book your own piece.')
        if piece and self.firing.bookings.filter(piece=piece).exists():
            self.add_error('piece', 'This piece is already booked into this firing.')
        return cleaned


class FiringFilterForm(HearthFormMixin, forms.Form):
    placeholders = {'q': 'Gas kiln'}
    q = forms.CharField(required=False, label='Search')
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'Any status'), *Firing.Status.choices],
    )
    kiln = forms.ModelChoiceField(
        queryset=Equipment.objects.filter(kind=Equipment.Kind.KILN).order_by('name'),
        required=False,
        empty_label='Any kiln',
    )
    sort = forms.ChoiceField(
        required=False,
        label='Sort',
        choices=[
            ('', 'Soonest'),
            ('hot', 'Hottest'),
            ('cool', 'Coolest'),
        ],
    )

    def filter(self, queryset):
        data = self.cleaned_data
        q = data.get('q')
        if q:
            queryset = queryset.filter(Q(kiln__name__icontains=q) | Q(notes__icontains=q))
        if data.get('status'):
            queryset = queryset.filter(status=data['status'])
        if data.get('kiln'):
            queryset = queryset.filter(kiln=data['kiln'])
        sorts = {'': 'scheduled_for', 'hot': '-temperature', 'cool': 'temperature'}
        return queryset.order_by(sorts[data.get('sort') or ''])