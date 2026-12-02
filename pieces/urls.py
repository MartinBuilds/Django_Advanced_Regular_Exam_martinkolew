from django.urls import path

from pieces.views import ClayDetailView, ClayListView, GlazeDetailView, GlazeListView

urlpatterns = [
    path('clays/', ClayListView.as_view(), name='clay_list'),
    path('clays/<slug:slug>/', ClayDetailView.as_view(), name='clay_detail'),
    path('glazes/', GlazeListView.as_view(), name='glaze_list'),
    path('glazes/<slug:slug>/', GlazeDetailView.as_view(), name='glaze_detail'),
]