__all__ = (
    "index",
    "CollectionDetailView",
    "CollectionListView",
    "CollectionCreateView",
    "CollectionUpdateView",
    "CollectionRelationCreateView",
    "UserLoginView",
    "UserLogoutView",
)

from django.shortcuts import render

from .collection_relations import CollectionRelationCreateView
from .collections import (
    CollectionCreateView,
    CollectionDetailView,
    CollectionListView,
    CollectionUpdateView,
)
from .users import UserLoginView, UserLogoutView


def index(request):
    return render(request, "main/index.html")
