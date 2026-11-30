from django.contrib import admin

from pieces.models import ClayBody, Glaze, Piece


@admin.register(ClayBody)
class ClayBodyAdmin(admin.ModelAdmin):
    list_display = ('name', 'cone', 'created_by')
    search_fields = ('name', 'cone')


@admin.register(Glaze)
class GlazeAdmin(admin.ModelAdmin):
    list_display = ('name', 'color', 'finish', 'food_safe', 'created_by')
    list_filter = ('finish', 'food_safe')
    search_fields = ('name', 'color')


@admin.register(Piece)
class PieceAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'studio', 'clay', 'status', 'created_at')
    list_filter = ('status', 'studio', 'clay')
    search_fields = ('title', 'owner__username')
    filter_horizontal = ('glazes',)