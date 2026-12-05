from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions

from api.serializers import BookingCreateSerializer, FiringSerializer, PieceSerializer
from firings.models import Firing
from pieces.models import Piece


class PublishedPieceView:
    serializer_class = PieceSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return (
            Piece.objects.published()
            .select_related('owner', 'clay', 'studio')
            .prefetch_related('glazes')
        )


class PublishedPieceListView(PublishedPieceView, generics.ListAPIView):
    pass


class PublishedPieceDetailView(PublishedPieceView, generics.RetrieveAPIView):
    pass


class FiringReadView:
    serializer_class = FiringSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Firing.objects.select_related('kiln', 'lead').prefetch_related('bookings__piece')


class FiringListView(FiringReadView, generics.ListAPIView):
    pass


class FiringDetailView(FiringReadView, generics.RetrieveAPIView):
    pass


class CanBookFiring(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.has_perm('firings.book_firing')


class BookingCreateView(generics.CreateAPIView):
    serializer_class = BookingCreateSerializer
    permission_classes = [permissions.IsAuthenticated, CanBookFiring]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['firing'] = get_object_or_404(Firing, pk=self.kwargs['pk'])
        return context