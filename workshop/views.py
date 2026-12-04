from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from accounts.mixins import OwnerRequiredMixin
from hearth.lists import FilteredListMixin
from workshop.forms import EquipmentForm, StudioFilterForm, StudioForm
from workshop.models import Equipment, Studio


class AboutView(TemplateView):
    template_name = 'workshop/about.html'


class StudioListView(FilteredListMixin, ListView):
    model = Studio
    template_name = 'workshop/studio_list.html'
    context_object_name = 'studios'
    filter_form_class = StudioFilterForm

    def get_queryset(self):
        return self.apply_filter(super().get_queryset())


class StudioDetailView(DetailView):
    model = Studio
    template_name = 'workshop/studio_detail.html'
    context_object_name = 'studio'

    def get_queryset(self):
        return Studio.objects.prefetch_related('equipment')


class StudioCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Studio
    form_class = StudioForm
    template_name = 'catalogue_form.html'
    permission_required = 'workshop.add_studio'
    extra_context = {'heading': 'New studio'}

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Studio saved.')
        return super().form_valid(form)


class StudioUpdateView(OwnerRequiredMixin, UpdateView):
    model = Studio
    form_class = StudioForm
    template_name = 'catalogue_form.html'
    owner_field = 'created_by'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Studio saved.')
        return super().form_valid(form)


class StudioDeleteView(OwnerRequiredMixin, DeleteView):
    model = Studio
    template_name = 'catalogue_confirm_delete.html'
    success_url = reverse_lazy('studio_list')
    owner_field = 'created_by'

    def form_valid(self, form):
        messages.success(self.request, 'Studio deleted.')
        return super().form_valid(form)


class EquipmentCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Equipment
    form_class = EquipmentForm
    template_name = 'catalogue_form.html'
    permission_required = 'workshop.add_equipment'
    extra_context = {'heading': 'New tool'}

    def form_valid(self, form):
        form.instance.added_by = self.request.user
        messages.success(self.request, 'Tool saved.')
        return super().form_valid(form)

    def get_success_url(self):
        tool = self.object
        if tool is None:
            return reverse('studio_list')
        return tool.studio.get_absolute_url()


class EquipmentUpdateView(OwnerRequiredMixin, UpdateView):
    model = Equipment
    form_class = EquipmentForm
    template_name = 'catalogue_form.html'
    owner_field = 'added_by'

    def form_valid(self, form):
        form.instance.added_by = self.request.user
        messages.success(self.request, 'Tool saved.')
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.studio.get_absolute_url()


class EquipmentDeleteView(OwnerRequiredMixin, DeleteView):
    model = Equipment
    template_name = 'catalogue_confirm_delete.html'
    owner_field = 'added_by'

    def form_valid(self, form):
        self.success_url = self.object.studio.get_absolute_url()
        messages.success(self.request, 'Tool deleted.')
        return super().form_valid(form)