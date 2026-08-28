__all__ = ("index", "CollectionDetailView", "UserLoginView", "UserLogoutView")

from django.shortcuts import render

from .collections import CollectionDetailView
from .users import UserLoginView, UserLogoutView


def index(request):
    return render(request, "main/index.html")
