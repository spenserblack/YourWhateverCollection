__all__ = (
    "index",
    "CollectionDetailView",
    "CollectionListView",
    "CollectionCreateView",
    "CollectionUpdateView",
    "CollectionRelationCreateView",
    "CollectionRelationDeleteView",
    "ItemCreateView",
    "ItemDetailView",
    "ItemUpdateView",
    "ItemDeleteView",
    "StatDefinitionCreateView",
    "StatDefinitionUpdateView",
    "StatDefinitionDeleteView",
    "UserLoginView",
    "UserLogoutView",
)

from django.shortcuts import render

from .collection_relations import (
    CollectionRelationCreateView,
    CollectionRelationDeleteView,
)
from .collections import (
    CollectionCreateView,
    CollectionDetailView,
    CollectionListView,
    CollectionUpdateView,
)
from .items import ItemCreateView, ItemDeleteView, ItemDetailView, ItemUpdateView
from .stat_definitions import (
    StatDefinitionCreateView,
    StatDefinitionDeleteView,
    StatDefinitionUpdateView,
)
from .users import UserLoginView, UserLogoutView


def index(request):
    return render(request, "main/index.html")
