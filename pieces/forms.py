from django import forms
from django.db.models import Q

from hearth.forms import HearthFormMixin
from pieces.models import ClayBody, Glaze, Piece
from workshop.models import Studio


class PieceForm(HearthFormMixin, forms.ModelForm):
    placeholders = {
        'title': 'Breakfast bowl',
        'notes': 'What is this piece for?',
    }

    class Meta:
        model = Piece
        fields = ('title', 'studio', 'clay', 'glazes', 'notes', 'photo')
        labels = {
            'glazes': 'Glazes',
        }
        help_texts = {
            'title': 'At least 3 characters.',
            'photo': 'Optional. JPG, PNG, or WEBP, up to 2 MB.',
            'notes': 'Only you see this until the piece is published.',
        }
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 4}),
            'glazes': forms.CheckboxSelectMultiple,
        }
        error_messages = {
            'title': {'required': 'Give the piece a title.'},
            'studio': {'required': 'Choose the studio where it was made.'},
            'clay': {'required': 'Choose a clay.'},
        }

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if photo and getattr(photo, 'size', 0) > 2 * 1024 * 1024:
            raise forms.ValidationError('The photo must be 2 MB or smaller.')
        return photo


class ClayForm(HearthFormMixin, forms.ModelForm):
    placeholders = {
        'name': 'Speckled stoneware',
        'cone': 'Cone 6',
    }

    class Meta:
        model = ClayBody
        fields = ('name', 'cone', 'description')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
        help_texts = {
            'cone': 'For example: cone 6.',
        }
        error_messages = {
            'name': {'required': 'Give the clay a name.'},
            'cone': {'required': 'Say which cone it fires to.'},
            'description': {'required': 'Describe the clay.'},
        }


class GlazeForm(HearthFormMixin, forms.ModelForm):
    placeholders = {
        'name': 'Ash celadon',
        'color': 'Pale green',
    }

    class Meta:
        model = Glaze
        fields = ('name', 'color', 'finish', 'food_safe', 'description')
        labels = {
            'food_safe': 'Food safe',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
        help_texts = {
            'food_safe': 'Tick this only when the glaze is safe for eating and drinking.',
        }
        error_messages = {
            'name': {'required': 'Give the glaze a name.'},
            'color': {'required': 'Describe the colour.'},
            'finish': {'required': 'Choose a finish.'},
            'description': {'required': 'Describe the glaze.'},
        }


class GalleryFilterForm(HearthFormMixin, forms.Form):
    placeholders = {'q': 'Breakfast bowl'}
    q = forms.CharField(required=False, label='Search')
    clay = forms.ModelChoiceField(
        queryset=ClayBody.objects.order_by('name'),
        required=False,
        empty_label='Any clay',
    )
    studio = forms.ModelChoiceField(
        queryset=Studio.objects.order_by('name'),
        required=False,
        empty_label='Any studio',
    )
    sort = forms.ChoiceField(
        required=False,
        label='Sort',
        choices=[
            ('', 'Newest'),
            ('title', 'Title'),
            ('clay', 'Clay'),
        ],
    )

    def filter(self, queryset):
        data = self.cleaned_data
        q = data.get('q')
        if q:
            queryset = queryset.filter(
                Q(title__icontains=q) | Q(clay__name__icontains=q) | Q(studio__name__icontains=q)
            )
        if data.get('clay'):
            queryset = queryset.filter(clay=data['clay'])
        if data.get('studio'):
            queryset = queryset.filter(studio=data['studio'])
        sorts = {'': '-created_at', 'title': 'title', 'clay': 'clay__name'}
        return queryset.order_by(sorts[data.get('sort') or ''])


class ClayFilterForm(HearthFormMixin, forms.Form):
    placeholders = {'q': 'stoneware'}
    q = forms.CharField(required=False, label='Search')
    sort = forms.ChoiceField(
        required=False,
        label='Sort',
        choices=[
            ('', 'Name'),
            ('cone', 'Cone'),
        ],
    )

    def filter(self, queryset):
        data = self.cleaned_data
        q = data.get('q')
        if q:
            queryset = queryset.filter(Q(name__icontains=q) | Q(cone__icontains=q))
        sorts = {'': 'name', 'cone': 'cone'}
        return queryset.order_by(sorts[data.get('sort') or ''])


class GlazeFilterForm(HearthFormMixin, forms.Form):
    placeholders = {'q': 'celadon'}
    q = forms.CharField(required=False, label='Search')
    finish = forms.ChoiceField(
        required=False,
        choices=[('', 'Any finish'), *Glaze.Finish.choices],
    )
    food_safe = forms.ChoiceField(
        required=False,
        label='Food safe',
        choices=[
            ('', 'Any'),
            ('yes', 'Food safe'),
            ('no', 'Not for food'),
        ],
    )
    sort = forms.ChoiceField(
        required=False,
        label='Sort',
        choices=[
            ('', 'Name'),
            ('color', 'Colour'),
        ],
    )

    def filter(self, queryset):
        data = self.cleaned_data
        q = data.get('q')
        if q:
            queryset = queryset.filter(Q(name__icontains=q) | Q(color__icontains=q))
        if data.get('finish'):
            queryset = queryset.filter(finish=data['finish'])
        if data.get('food_safe') == 'yes':
            queryset = queryset.filter(food_safe=True)
        elif data.get('food_safe') == 'no':
            queryset = queryset.filter(food_safe=False)
        sorts = {'': 'name', 'color': 'color'}
        return queryset.order_by(sorts[data.get('sort') or ''])