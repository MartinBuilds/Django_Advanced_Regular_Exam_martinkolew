from django.contrib import admin

from workshop.models import Equipment, Studio


@admin.register(Studio)
class StudioAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'created_by', 'created_at')
    search_fields = ('name', 'address')


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'kind', 'studio', 'max_temperature', 'is_active')
    list_filter = ('kind', 'is_active', 'studio')
    search_fields = ('name',)