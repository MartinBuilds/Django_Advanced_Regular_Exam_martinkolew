from rest_framework import serializers

from firings.models import Firing, FiringBooking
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


class BookingCreateSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()
    booked_by = serializers.SerializerMethodField()

    class Meta:
        model = FiringBooking
        fields = ('id', 'piece', 'title', 'url', 'booked_by', 'booked_at')
        read_only_fields = ('id', 'booked_at')
        extra_kwargs = {
            'piece': {
                'error_messages': {
                    'required': 'Choose one of your pieces.',
                    'does_not_exist': 'Choose one of your pieces.',
                    'incorrect_type': 'Choose one of your pieces.',
                },
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        if user is not None and user.is_authenticated:
            self.fields['piece'].queryset = Piece.objects.filter(owner=user)
        else:
            self.fields['piece'].queryset = Piece.objects.none()

    def validate_piece(self, piece):
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        if user is None or piece.owner_id != user.id:
            raise serializers.ValidationError('You can only book your own piece.')
        return piece

    def validate(self, attrs):
        firing = self.context['firing']
        piece = attrs.get('piece')
        if not firing.accepts_bookings():
            raise serializers.ValidationError('This firing is not open for booking.')
        if piece is not None and firing.bookings.filter(piece=piece).exists():
            raise serializers.ValidationError(
                {'piece': 'This piece is already booked into this firing.'}
            )
        return attrs

    def create(self, validated_data):
        return FiringBooking.objects.create(
            firing=self.context['firing'],
            booked_by=self.context['request'].user,
            piece=validated_data['piece'],
        )

    def get_title(self, booking):
        return booking.piece.title

    def get_url(self, booking):
        request = self.context.get('request')
        path = booking.piece.get_absolute_url()
        if request is None:
            return path
        return request.build_absolute_uri(path)

    def get_booked_by(self, booking):
        return booking.booked_by.get_full_name() or booking.booked_by.username