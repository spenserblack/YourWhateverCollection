"""
Views related to relations betweeen collections.
"""

__all__ = ("CollectionRelationCreateView", "CollectionRelationDeleteView")

from typing import override

from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView

from ..forms import CollectionRelationConfirmDelete, collection_relation_form_factory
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


class CollectionRelationDeleteView(
    UserPassesTestMixin, SuccessMessageMixin, DeleteView
):
    model = CollectionRelationModel
    form_class = CollectionRelationConfirmDelete

    success_url = reverse_lazy("main:index")
    success_message = "Removed relationship."

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.left_collection = get_object_or_404(
            CollectionModel, pk=kwargs["left__pk"], slug=kwargs["left__slug"]
        )
        self.right_collection = get_object_or_404(
            CollectionModel, pk=kwargs["right__pk"], slug=kwargs["right__slug"]
        )

    @override
    def get_object(self, queryset=None):
        if queryset is None:
            queryset = self.get_queryset()
        return get_object_or_404(
            queryset, left=self.left_collection, right=self.right_collection
        )

    @override
    def test_func(self):
        user = self.request.user
        return (
            user.is_authenticated
            and (
                user in self.left_collection.owners.all()
                or user in self.right_collection.owners.all()
            )
        ) or user.has_perm("main.delete_collectionrelation")

    @override
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"left": self.left_collection, "right": self.right_collection})
        return context

    @override
    def get_form(self, *args, **kwargs):
        # NOTE: We cache the form object to use for redirects.
        self._form: CollectionRelationConfirmDelete = super().get_form(*args, **kwargs)
        return self._form

    @override
    def get_initial(self):
        return {"next": self.request.GET.get("next")}

    @override
    def get_success_url(self):
        return self._form.redirect_url() or self.success_url
