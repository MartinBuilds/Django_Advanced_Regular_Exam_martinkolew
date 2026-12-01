from django.urls import path

from accounts.views import RegisterView, StudioLoginView, StudioLogoutView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', StudioLoginView.as_view(), name='login'),
    path('logout/', StudioLogoutView.as_view(), name='logout'),
]