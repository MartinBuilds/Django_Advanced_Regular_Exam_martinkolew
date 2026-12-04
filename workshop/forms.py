from django import forms
from django.db.models import Q

from hearth.forms import HearthFormMixin
from workshop.models import Equipment, Studio


class StudioForm(HearthFormMixin, forms.ModelForm):
    placeholders = {
        'name': 'Riverside kiln room',
        'address': '12 River Lane',
    }

    class Meta:
        model = Studio
        fields = ('name', 'address', 'description')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
        help_texts = {
            'description': 'What happens in this room.',
        }
        error_messages = {
            'name': {'required': 'Give the studio a name.'},
            'address': {'required': 'Add an address.'},
            'description': {'required': 'Describe the studio.'},
        }


class EquipmentForm(HearthFormMixin, forms.ModelForm):
    added_by_display = forms.CharField(
        label='Added by',
        required=False,
        disabled=True,
        help_text='The steward who added this tool. This cannot be changed.',
    )
    placeholders = {
        'name': 'Gas kiln',
        'notes': 'Where it stands and how it is used.',
    }

    class Meta:
        model = Equipment
        fields = ('studio', 'name', 'kind', 'max_temperature', 'is_active', 'notes')
        labels = {
            'max_temperature': 'Maximum temperature (°C)',
            'is_active': 'In use',
        }
        help_texts = {
            'max_temperature': 'Required for a kiln. Leave empty for other tools.',
        }
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
        error_messages = {
            'name': {'required': 'Give the tool a name.'},
            'kind': {'required': 'Choose what kind of tool this is.'},
            'studio': {'required': 'Choose the studio.'},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            person = self.instance.added_by
            self.fields['added_by_display'].initial = person.get_full_name() or person.username
        else:
            self.fields.pop('added_by_display', None)


class StudioFilterForm(HearthFormMixin, forms.Form):
    placeholders = {'q': 'Riverside'}
    q = forms.CharField(required=False, label='Search')
    sort = forms.ChoiceField(
        required=False,
        label='Sort',
        choices=[
            ('', 'Name'),
            ('newest', 'Newest'),
        ],
    )

    def filter(self, queryset):
        data = self.cleaned_data
        q = data.get('q')
        if q:
            queryset = queryset.filter(Q(name__icontains=q) | Q(address__icontains=q))
        sorts = {'': 'name', 'newest': '-created_at'}
        return queryset.order_by(sorts[data.get('sort') or ''])