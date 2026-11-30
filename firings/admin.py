from django.contrib import admin

from firings.models import Firing, FiringBooking


@admin.register(Firing)
class FiringAdmin(admin.ModelAdmin):
    list_display = ('kiln', 'lead', 'scheduled_for', 'temperature', 'status')
    list_filter = ('status', 'kiln')
    search_fields = ('kiln__name', 'lead__username')


@admin.register(FiringBooking)
class FiringBookingAdmin(admin.ModelAdmin):
    list_display = ('firing', 'piece', 'booked_by', 'booked_at')
    list_filter = ('firing',)