__all__ = ("index",)

from django.shortcuts import render


def index(request):
    return render(request, "main/index.html")
