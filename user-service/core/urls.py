from django.urls import path

from .views import HealthView, LoginView, MeView, RefreshView, RegisterView, UserListView


urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/refresh/", RefreshView.as_view(), name="refresh"),
    path("users/me/", MeView.as_view(), name="me"),
    path("users/", UserListView.as_view(), name="users"),
]
