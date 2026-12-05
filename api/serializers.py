from rest_framework import serializers

from firings.models import Firing
from pieces.models import Piece


class PieceSerializer(serializers.ModelSerializer):
    owner = serializers.SerializerMethodField()
    studio = serializers.StringRelatedField()
    clay = serializers.StringRelatedField()
    glazes = serializers.StringRelatedField(many=True)
    url = serializers.SerializerMethodField()

    class Meta:
        model = Piece
        fields = (
            'id',
            'title',
            'slug',
            'owner',
            'studio',
            'clay',
            'glazes',
            'notes',
            'photo',
            'status',
            'url',
            'created_at',
        )

    def get_owner(self, piece):
        return piece.owner.get_full_name() or piece.owner.username

    def get_url(self, piece):
        request = self.context.get('request')
        path = piece.get_absolute_url()
        if request is None:
            return path
        return request.build_absolute_uri(path)


def _piece_is_visible(piece, request):
    if piece.status == piece.Status.PUBLISHED:
        return True
    user = getattr(request, 'user', None)
    return bool(user and user.is_authenticated and piece.owner_id == user.id)


class FiringBookingSerializer(serializers.Serializer):
    title = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()

    def get_title(self, booking):
        piece = booking.piece
        if _piece_is_visible(piece, self.context.get('request')):
            return piece.title
        return 'Private piece'

    def get_url(self, booking):
        piece = booking.piece
        request = self.context.get('request')
        if not _piece_is_visible(piece, request):
            return None
        path = piece.get_absolute_url()
        if request is None:
            return path
        return request.build_absolute_uri(path)


class FiringSerializer(serializers.ModelSerializer):
    kiln = serializers.StringRelatedField()
    lead = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()
    accepts_bookings = serializers.SerializerMethodField()
    bookings = FiringBookingSerializer(many=True, read_only=True)

    class Meta:
        model = Firing
        fields = (
            'id',
            'kiln',
            'lead',
            'scheduled_for',
            'temperature',
            'status',
            'notes',
            'accepts_bookings',
            'url',
            'bookings',
        )

    def get_lead(self, firing):
        return firing.lead.get_full_name() or firing.lead.username

    def get_accepts_bookings(self, firing):
        return firing.accepts_bookings()

    def get_url(self, firing):
        request = self.context.get('request')
        path = firing.get_absolute_url()
        if request is None:
            return path
        return request.build_absolute_uri(path)