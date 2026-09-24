"""
Views related to relations betweeen collections.
"""

__all__ = ("CollectionRelationCreateView",)

from typing import override

from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404
from django.views.generic import CreateView

from ..forms import collection_relation_form_factory
from ..models import Collection as CollectionModel
from ..models import CollectionRelation as CollectionRelationModel


class CollectionRelationCreateView(
    UserPassesTestMixin, SuccessMessageMixin, CreateView
):
    model = CollectionRelationModel

    success_message = "Created a relationship between %(left)s and %(right)s"

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        collection_pk = kwargs.get("collection__pk")
        collection_slug = kwargs.get("collection__slug")
        if collection_pk is not None and collection_slug is not None:
            self.collection = get_object_or_404(
                CollectionModel, pk=collection_pk, slug=collection_slug
            )
        else:
            self.collection = None

    @override
    def test_func(self):
        user = self.request.user
        return (
            self.collection is not None
            and user.is_authenticated
            and user in self.collection.owners.all()
        ) or user.has_perm("main.add_collectionrelation")

    @override
    def get_form_class(self):
        return collection_relation_form_factory(self.request.user)

    @override
    def get_initial(self):
        initial = super().get_initial()
        if self.collection is not None:
            initial["left"] = self.collection
        return initial

    @override
    def get_success_url(self):
        return self.object.left.get_absolute_url()
