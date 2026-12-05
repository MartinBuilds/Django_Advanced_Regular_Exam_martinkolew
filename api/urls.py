from django.urls import path

from api.views import (
    BookingCreateView,
    FiringDetailView,
    FiringListView,
    PublishedPieceDetailView,
    PublishedPieceListView,
)

urlpatterns = [
    path('pieces/', PublishedPieceListView.as_view(), name='api_piece_list'),
    path('pieces/<int:pk>/', PublishedPieceDetailView.as_view(), name='api_piece_detail'),
    path('firings/', FiringListView.as_view(), name='api_firing_list'),
    path('firings/<int:pk>/', FiringDetailView.as_view(), name='api_firing_detail'),
    path('firings/<int:pk>/bookings/', BookingCreateView.as_view(), name='api_booking_create'),
]