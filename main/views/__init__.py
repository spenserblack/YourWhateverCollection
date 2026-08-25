__all__ = ("index", "UserLoginView", "UserLogoutView")

from django.shortcuts import render

from .users import UserLoginView, UserLogoutView


def index(request):
    return render(request, "main/index.html")
