from django.views.generic import DetailView, ListView

from pieces.models import ClayBody, Glaze, Piece


class ClayListView(ListView):
    model = ClayBody
    template_name = 'pieces/clay_list.html'
    context_object_name = 'clays'


class ClayDetailView(DetailView):
    model = ClayBody
    template_name = 'pieces/clay_detail.html'
    context_object_name = 'clay'


class GlazeListView(ListView):
    model = Glaze
    template_name = 'pieces/glaze_list.html'
    context_object_name = 'glazes'


class GlazeDetailView(DetailView):
    model = Glaze
    template_name = 'pieces/glaze_detail.html'
    context_object_name = 'glaze'


class GalleryView(ListView):
    template_name = 'pieces/gallery.html'
    context_object_name = 'pieces'

    def get_queryset(self):
        return Piece.objects.published().select_related('clay', 'studio').prefetch_related('glazes')


class PieceDetailView(DetailView):
    template_name = 'pieces/piece_detail.html'
    context_object_name = 'piece'

    def get_queryset(self):
        return Piece.objects.published().select_related('clay', 'studio', 'owner').prefetch_related('glazes')