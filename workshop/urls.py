from django.urls import path

from workshop.views import (
    AboutView,
    EquipmentCreateView,
    EquipmentDeleteView,
    EquipmentUpdateView,
    StudioCreateView,
    StudioDeleteView,
    StudioDetailView,
    StudioListView,
    StudioUpdateView,
)

urlpatterns = [
    path('about/', AboutView.as_view(), name='about'),
    path('studios/new/', StudioCreateView.as_view(), name='studio_create'),
    path('studios/<slug:slug>/edit/', StudioUpdateView.as_view(), name='studio_update'),
    path('studios/<slug:slug>/delete/', StudioDeleteView.as_view(), name='studio_delete'),
    path('studios/', StudioListView.as_view(), name='studio_list'),
    path('studios/<slug:slug>/', StudioDetailView.as_view(), name='studio_detail'),
    path('equipment/new/', EquipmentCreateView.as_view(), name='equipment_create'),
    path('equipment/<int:pk>/edit/', EquipmentUpdateView.as_view(), name='equipment_update'),
    path('equipment/<int:pk>/delete/', EquipmentDeleteView.as_view(), name='equipment_delete'),
]