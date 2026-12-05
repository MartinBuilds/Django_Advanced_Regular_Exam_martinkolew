from rest_framework import generics, permissions

from api.serializers import PieceSerializer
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