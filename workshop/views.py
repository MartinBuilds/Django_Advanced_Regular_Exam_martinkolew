from django.views.generic import DetailView, ListView, TemplateView

from workshop.models import Studio


class AboutView(TemplateView):
    template_name = 'workshop/about.html'


class StudioListView(ListView):
    model = Studio
    template_name = 'workshop/studio_list.html'
    context_object_name = 'studios'


class StudioDetailView(DetailView):
    model = Studio
    template_name = 'workshop/studio_detail.html'
    context_object_name = 'studio'

    def get_queryset(self):
        return Studio.objects.prefetch_related('equipment')