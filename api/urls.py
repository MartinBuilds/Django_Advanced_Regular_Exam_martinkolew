from django.urls import path

from api.views import PublishedPieceDetailView, PublishedPieceListView

urlpatterns = [
    path('pieces/', PublishedPieceListView.as_view(), name='api_piece_list'),
    path('pieces/<int:pk>/', PublishedPieceDetailView.as_view(), name='api_piece_detail'),
]