from django.urls import path

from . import views

app_name = "main"

urlpatterns = (
    path("", views.index, name="index"),
    path("users/login/", views.UserLoginView.as_view(), name="login"),
    path("users/logout/", views.UserLogoutView.as_view(), name="logout"),
)
