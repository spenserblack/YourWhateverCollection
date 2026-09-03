from django.urls import path, register_converter

from . import converters, views

app_name = "main"

register_converter(converters.MultiplePkAndSlugConverter, "pks-and-slugs")

urlpatterns = (
    path("", views.index, name="index"),
    path(
        "collections/",
        views.CollectionListView.as_view(),
        name="collection-list",
    ),
    path(
        "collections/<pks-and-slugs:collections>/",
        views.CollectionDetailView.as_view(),
        name="collection-detail",
    ),
    path("users/login/", views.UserLoginView.as_view(), name="login"),
    path("users/logout/", views.UserLogoutView.as_view(), name="logout"),
)
