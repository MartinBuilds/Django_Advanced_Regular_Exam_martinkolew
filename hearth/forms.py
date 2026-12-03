from django import forms


class HearthFormMixin:
    placeholders = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, text in self.placeholders.items():
            if name in self.fields:
                self.fields[name].widget.attrs['placeholder'] = text
        style_form(self)


def style_form(form):
    for field in form.fields.values():
        widget = field.widget
        if isinstance(widget, forms.CheckboxSelectMultiple):
            css = 'form-check-list'
        elif isinstance(widget, forms.CheckboxInput):
            css = 'form-check-input'
        elif isinstance(widget, forms.Select):
            css = 'form-select'
        else:
            css = 'form-control'
        existing = widget.attrs.get('class', '')
        if css not in existing.split():
            widget.attrs['class'] = f'{existing} {css}'.strip()