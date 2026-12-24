__all__ = (
    "index",
    "CollectionDetailView",
    "CollectionListView",
    "CollectionCreateView",
    "CollectionUpdateView",
    "CollectionDeleteView",
    "CollectionRelationCreateView",
    "CollectionRelationDeleteView",
    "ItemCreateView",
    "ItemDetailView",
    "ItemUpdateView",
    "ItemDeleteView",
    "ItemRelationCreateView",
    "ItemRelationDeleteView",
    "StatDefinitionCreateView",
    "StatDefinitionUpdateView",
    "StatDefinitionDeleteView",
    "UserLoginView",
    "UserLogoutView",
    "UserRegisterView",
    "UserProfileView",
)

from django.shortcuts import render

from .collection_relations import (
    CollectionRelationCreateView,
    CollectionRelationDeleteView,
)
from .collections import (
    CollectionCreateView,
    CollectionDeleteView,
    CollectionDetailView,
    CollectionListView,
    CollectionUpdateView,
)
from .item_relations import ItemRelationCreateView, ItemRelationDeleteView
from .items import ItemCreateView, ItemDeleteView, ItemDetailView, ItemUpdateView
from .stat_definitions import (
    StatDefinitionCreateView,
    StatDefinitionDeleteView,
    StatDefinitionUpdateView,
)
from .users import UserLoginView, UserLogoutView, UserProfileView, UserRegisterView


def index(request):
    return render(request, "main/index.html")
