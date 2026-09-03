__all__ = (
    "index",
    "CollectionDetailView",
    "CollectionListView",
    "UserLoginView",
    "UserLogoutView",
)

from django.shortcuts import render

from .collections import CollectionDetailView, CollectionListView
from .users import UserLoginView, UserLogoutView


def index(request):
    return render(request, "main/index.html")
