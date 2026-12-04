class FilteredListMixin:
    filter_form_class = None

    def get_filter_form(self):
        if not hasattr(self, '_filter_form'):
            self._filter_form = self.filter_form_class(self.request.GET)
        return self._filter_form

    def apply_filter(self, queryset):
        form = self.get_filter_form()
        if form.is_valid():
            return form.filter(queryset)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        form = self.get_filter_form()
        context['filter_form'] = form
        context['filtered'] = form.is_valid() and any(form.cleaned_data.values())
        return context