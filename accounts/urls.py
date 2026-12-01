from django.urls import path

from accounts.views import (
    ProfileUpdateView,
    ProfileView,
    RegisterView,
    StudioLoginView,
    StudioLogoutView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', StudioLoginView.as_view(), name='login'),
    path('logout/', StudioLogoutView.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/edit/', ProfileUpdateView.as_view(), name='profile_edit'),
]