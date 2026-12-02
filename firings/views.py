from django.views.generic import DetailView, ListView

from firings.models import Firing


class FiringListView(ListView):
    template_name = 'firings/firing_list.html'
    context_object_name = 'firings'

    def get_queryset(self):
        return Firing.objects.select_related('kiln', 'lead')


class FiringDetailView(DetailView):
    template_name = 'firings/firing_detail.html'
    context_object_name = 'firing'

    def get_queryset(self):
        return Firing.objects.select_related('kiln', 'lead').prefetch_related('bookings__piece')