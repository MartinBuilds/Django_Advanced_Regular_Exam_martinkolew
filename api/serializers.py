from rest_framework import serializers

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