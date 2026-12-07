from django.contrib import admin

from firings.models import Firing, FiringBooking, Job, Notification


@admin.register(Firing)
class FiringAdmin(admin.ModelAdmin):
    list_display = ('kiln', 'lead', 'scheduled_for', 'temperature', 'status')
    list_filter = ('status', 'kiln')
    search_fields = ('kiln__name', 'lead__username')


@admin.register(FiringBooking)
class FiringBookingAdmin(admin.ModelAdmin):
    list_display = ('firing', 'piece', 'booked_by', 'booked_at')
    list_filter = ('firing',)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('kind', 'firing', 'status', 'created_at', 'finished_at')
    list_filter = ('status', 'kind')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'firing', 'created_at', 'read_at')
    list_filter = ('created_at',)