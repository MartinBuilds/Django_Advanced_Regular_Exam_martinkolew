from django.urls import path

from firings.views import FiringDetailView, FiringListView

urlpatterns = [
    path('firings/', FiringListView.as_view(), name='firing_list'),
    path('firings/<int:pk>/', FiringDetailView.as_view(), name='firing_detail'),
]