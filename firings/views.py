from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from accounts.mixins import OwnerRequiredMixin
from firings.forms import BookingForm, FiringFilterForm, FiringForm
from firings.models import Firing, FiringBooking, Notification
from hearth.lists import FilteredListMixin


class NotificationListView(LoginRequiredMixin, ListView):
    template_name = 'firings/notification_list.html'
    context_object_name = 'notices'

    def get_queryset(self):
        return (
            Notification.objects.filter(recipient=self.request.user)
            .select_related('firing', 'firing__kiln')
        )


class FiringListView(FilteredListMixin, ListView):
    template_name = 'firings/firing_list.html'
    context_object_name = 'firings'
    filter_form_class = FiringFilterForm

    def get_queryset(self):
        firings = Firing.objects.select_related('kiln', 'lead')
        return self.apply_filter(firings)


class FiringDetailView(DetailView):
    template_name = 'firings/firing_detail.html'
    context_object_name = 'firing'

    def get_queryset(self):
        return Firing.objects.select_related('kiln', 'lead').prefetch_related('bookings__piece')


class FiringCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Firing
    form_class = FiringForm
    template_name = 'catalogue_form.html'
    permission_required = 'firings.add_firing'
    extra_context = {'heading': 'New firing'}

    def form_valid(self, form):
        form.instance.lead = self.request.user
        messages.success(self.request, 'Firing saved.')
        return super().form_valid(form)


class FiringUpdateView(OwnerRequiredMixin, UpdateView):
    model = Firing
    form_class = FiringForm
    template_name = 'catalogue_form.html'
    owner_field = 'lead'

    def form_valid(self, form):
        form.instance.lead = self.request.user
        messages.success(self.request, 'Firing saved.')
        return super().form_valid(form)


class FiringDeleteView(OwnerRequiredMixin, DeleteView):
    model = Firing
    template_name = 'catalogue_confirm_delete.html'
    success_url = reverse_lazy('firing_list')
    owner_field = 'lead'

    def form_valid(self, form):
        messages.success(self.request, 'Firing deleted.')
        return super().form_valid(form)


class BookingCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = FiringBooking
    form_class = BookingForm
    template_name = 'firings/booking_form.html'
    permission_required = 'firings.book_firing'

    def dispatch(self, request, *args, **kwargs):
        self.firing = get_object_or_404(Firing.objects.select_related('kiln'), pk=kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['firing'] = self.firing
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['firing'] = self.firing
        return context

    def form_valid(self, form):
        form.instance.firing = self.firing
        form.instance.booked_by = self.request.user
        messages.success(self.request, 'Piece booked.')
        return super().form_valid(form)

    def get_success_url(self):
        return self.firing.get_absolute_url()


class BookingDeleteView(OwnerRequiredMixin, DeleteView):
    model = FiringBooking
    template_name = 'catalogue_confirm_delete.html'
    owner_field = 'booked_by'
    pk_url_kwarg = 'booking_pk'

    def get_queryset(self):
        return FiringBooking.objects.filter(firing_id=self.kwargs['pk']).select_related('firing')

    def form_valid(self, form):
        self.success_url = self.object.firing.get_absolute_url()
        messages.success(self.request, 'Booking removed.')
        return super().form_valid(form)