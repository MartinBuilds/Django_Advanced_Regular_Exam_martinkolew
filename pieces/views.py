from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from accounts.mixins import OwnerRequiredMixin
from hearth.lists import FilteredListMixin
from pieces.forms import ClayFilterForm, ClayForm, GalleryFilterForm, GlazeFilterForm, GlazeForm, PieceForm
from pieces.models import ClayBody, Glaze, Piece


class ClayListView(FilteredListMixin, ListView):
    model = ClayBody
    template_name = 'pieces/clay_list.html'
    context_object_name = 'clays'
    filter_form_class = ClayFilterForm

    def get_queryset(self):
        return self.apply_filter(super().get_queryset())


class ClayDetailView(DetailView):
    model = ClayBody
    template_name = 'pieces/clay_detail.html'
    context_object_name = 'clay'


class GlazeListView(FilteredListMixin, ListView):
    model = Glaze
    template_name = 'pieces/glaze_list.html'
    context_object_name = 'glazes'
    filter_form_class = GlazeFilterForm

    def get_queryset(self):
        return self.apply_filter(super().get_queryset())


class GlazeDetailView(DetailView):
    model = Glaze
    template_name = 'pieces/glaze_detail.html'
    context_object_name = 'glaze'


class GalleryView(FilteredListMixin, ListView):
    template_name = 'pieces/gallery.html'
    context_object_name = 'pieces'
    filter_form_class = GalleryFilterForm

    def get_queryset(self):
        pieces = Piece.objects.published().select_related('clay', 'studio').prefetch_related('glazes')
        return self.apply_filter(pieces)


class PieceDetailView(DetailView):
    template_name = 'pieces/piece_detail.html'
    context_object_name = 'piece'

    def get_queryset(self):
        pieces = Piece.objects.published()
        if self.request.user.is_authenticated:
            pieces = pieces | Piece.objects.filter(owner=self.request.user)
        return pieces.distinct().select_related('clay', 'studio', 'owner').prefetch_related('glazes')


class MyPiecesView(LoginRequiredMixin, ListView):
    template_name = 'pieces/my_pieces.html'
    context_object_name = 'pieces'

    def get_queryset(self):
        return Piece.objects.filter(owner=self.request.user).select_related('clay', 'studio')


class PieceCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Piece
    form_class = PieceForm
    template_name = 'pieces/piece_form.html'
    permission_required = 'pieces.add_piece'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, 'Piece saved as a draft.')
        return super().form_valid(form)


class PieceUpdateView(OwnerRequiredMixin, UpdateView):
    model = Piece
    form_class = PieceForm
    template_name = 'pieces/piece_form.html'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, 'Piece saved.')
        return super().form_valid(form)


class ClayCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = ClayBody
    form_class = ClayForm
    template_name = 'catalogue_form.html'
    permission_required = 'pieces.add_claybody'
    extra_context = {'heading': 'New clay'}

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Clay saved.')
        return super().form_valid(form)


class ClayUpdateView(OwnerRequiredMixin, UpdateView):
    model = ClayBody
    form_class = ClayForm
    template_name = 'catalogue_form.html'
    owner_field = 'created_by'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Clay saved.')
        return super().form_valid(form)


class ClayDeleteView(OwnerRequiredMixin, DeleteView):
    model = ClayBody
    template_name = 'catalogue_confirm_delete.html'
    success_url = reverse_lazy('clay_list')
    owner_field = 'created_by'

    def form_valid(self, form):
        messages.success(self.request, 'Clay deleted.')
        return super().form_valid(form)


class GlazeCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Glaze
    form_class = GlazeForm
    template_name = 'catalogue_form.html'
    permission_required = 'pieces.add_glaze'
    extra_context = {'heading': 'New glaze'}

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Glaze saved.')
        return super().form_valid(form)


class GlazeUpdateView(OwnerRequiredMixin, UpdateView):
    model = Glaze
    form_class = GlazeForm
    template_name = 'catalogue_form.html'
    owner_field = 'created_by'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Glaze saved.')
        return super().form_valid(form)


class GlazeDeleteView(OwnerRequiredMixin, DeleteView):
    model = Glaze
    template_name = 'catalogue_confirm_delete.html'
    success_url = reverse_lazy('glaze_list')
    owner_field = 'created_by'

    def form_valid(self, form):
        messages.success(self.request, 'Glaze deleted.')
        return super().form_valid(form)


class PieceDeleteView(OwnerRequiredMixin, DeleteView):
    model = Piece
    template_name = 'pieces/piece_confirm_delete.html'
    success_url = reverse_lazy('my_pieces')

    def form_valid(self, form):
        messages.success(self.request, 'Piece deleted.')
        return super().form_valid(form)