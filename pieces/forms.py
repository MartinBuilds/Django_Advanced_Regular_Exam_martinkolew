from django import forms

from hearth.forms import HearthFormMixin
from pieces.models import Piece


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