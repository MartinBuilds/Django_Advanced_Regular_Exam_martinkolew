from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from accounts.models import User


@admin.register(User)
class HearthUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Membership', {
            'fields': ('phone', 'bio', 'membership_started'),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Membership', {
            'fields': ('phone', 'bio', 'membership_started'),
        }),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'phone')