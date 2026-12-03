from django.urls import path

from pieces.views import (
    ClayDetailView,
    ClayListView,
    ClayCreateView,
    ClayDeleteView,
    ClayUpdateView,
    GalleryView,
    GlazeCreateView,
    GlazeDeleteView,
    GlazeDetailView,
    GlazeListView,
    GlazeUpdateView,
    MyPiecesView,
    PieceCreateView,
    PieceDeleteView,
    PieceDetailView,
    PieceUpdateView,
)

urlpatterns = [
    path('gallery/', GalleryView.as_view(), name='gallery'),
    path('pieces/mine/', MyPiecesView.as_view(), name='my_pieces'),
    path('pieces/new/', PieceCreateView.as_view(), name='piece_create'),
    path('pieces/<slug:slug>/edit/', PieceUpdateView.as_view(), name='piece_update'),
    path('pieces/<slug:slug>/delete/', PieceDeleteView.as_view(), name='piece_delete'),
    path('pieces/<slug:slug>/', PieceDetailView.as_view(), name='piece_detail'),
    path('clays/new/', ClayCreateView.as_view(), name='clay_create'),
    path('clays/<slug:slug>/edit/', ClayUpdateView.as_view(), name='clay_update'),
    path('clays/<slug:slug>/delete/', ClayDeleteView.as_view(), name='clay_delete'),
    path('clays/', ClayListView.as_view(), name='clay_list'),
    path('clays/<slug:slug>/', ClayDetailView.as_view(), name='clay_detail'),
    path('glazes/new/', GlazeCreateView.as_view(), name='glaze_create'),
    path('glazes/<slug:slug>/edit/', GlazeUpdateView.as_view(), name='glaze_update'),
    path('glazes/<slug:slug>/delete/', GlazeDeleteView.as_view(), name='glaze_delete'),
    path('glazes/', GlazeListView.as_view(), name='glaze_list'),
    path('glazes/<slug:slug>/', GlazeDetailView.as_view(), name='glaze_detail'),
]