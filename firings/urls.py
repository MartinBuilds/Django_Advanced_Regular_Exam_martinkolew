from django.urls import path

from firings.views import (
    BookingCreateView,
    BookingDeleteView,
    FiringCreateView,
    FiringDeleteView,
    FiringDetailView,
    FiringListView,
    FiringUpdateView,
    NotificationListView,
)

urlpatterns = [
    path('notices/', NotificationListView.as_view(), name='notice_list'),
    path('firings/new/', FiringCreateView.as_view(), name='firing_create'),
    path('firings/<int:pk>/edit/', FiringUpdateView.as_view(), name='firing_update'),
    path('firings/<int:pk>/delete/', FiringDeleteView.as_view(), name='firing_delete'),
    path('firings/<int:pk>/book/', BookingCreateView.as_view(), name='booking_create'),
    path('firings/<int:pk>/bookings/<int:booking_pk>/delete/', BookingDeleteView.as_view(), name='booking_delete'),
    path('firings/', FiringListView.as_view(), name='firing_list'),
    path('firings/<int:pk>/', FiringDetailView.as_view(), name='firing_detail'),
]