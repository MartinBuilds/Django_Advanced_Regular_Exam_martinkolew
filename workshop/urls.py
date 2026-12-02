from django.urls import path

from workshop.views import AboutView, StudioDetailView, StudioListView

urlpatterns = [
    path('about/', AboutView.as_view(), name='about'),
    path('studios/', StudioListView.as_view(), name='studio_list'),
    path('studios/<slug:slug>/', StudioDetailView.as_view(), name='studio_detail'),
]