from django.urls import path

from pieces.views import (
    ClayDetailView,
    ClayListView,
    GalleryView,
    GlazeDetailView,
    GlazeListView,
    PieceDetailView,
)

urlpatterns = [
    path('gallery/', GalleryView.as_view(), name='gallery'),
    path('pieces/<slug:slug>/', PieceDetailView.as_view(), name='piece_detail'),
    path('clays/', ClayListView.as_view(), name='clay_list'),
    path('clays/<slug:slug>/', ClayDetailView.as_view(), name='clay_detail'),
    path('glazes/', GlazeListView.as_view(), name='glaze_list'),
    path('glazes/<slug:slug>/', GlazeDetailView.as_view(), name='glaze_detail'),
]