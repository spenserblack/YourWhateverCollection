"""
Views related to relations betweeen collections.
"""

__all__ = ("CollectionRelationCreateView", "CollectionRelationDeleteView")

from typing import override

from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DeleteView

from ..forms import collection_relation_form_factory
from ..models import Collection as CollectionModel
from ..models import CollectionRelation as CollectionRelationModel
from ..models import ItemRelation as ItemRelationModel


class CollectionRelationCreateView(
    UserPassesTestMixin, SuccessMessageMixin, CreateView
):
    model = CollectionRelationModel

    success_message = _("Created a relationship with %(related_collection)s")

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.collection = get_object_or_404(
            CollectionModel,
            pk=kwargs["collection__pk"],
            slug=kwargs["collection__slug"],
        )

    @override
    def test_func(self):
        user = self.request.user
        return self.collection.is_owned_by(user) or user.has_perm(
            "main.add_collectionrelation"
        )

    @override
    def get_form_class(self):
        return collection_relation_form_factory(self.request.user)

    @override
    def form_valid(self, form):
        form.instance.collection = self.collection
        response = super().form_valid(form)
        if form.should_save_reverse():
            form.save_reverse()
        return response

    @override
    def get_success_url(self):
        return self.collection.get_absolute_url()


class CollectionRelationDeleteView(
    UserPassesTestMixin, SuccessMessageMixin, DeleteView
):
    model = CollectionRelationModel

    success_message = _("Removed relationship.")

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.collection = get_object_or_404(
            CollectionModel,
            pk=kwargs["collection__pk"],
            slug=kwargs["collection__slug"],
        )
        self.related_collection = get_object_or_404(
            CollectionModel,
            pk=kwargs["related_collection__pk"],
            slug=kwargs["related_collection__slug"],
        )

    @override
    def get_object(self, queryset=None):
        if queryset is None:
            queryset = self.get_queryset()
        return get_object_or_404(
            queryset,
            collection=self.collection,
            related_collection=self.related_collection,
        )

    @override
    def test_func(self):
        user = self.request.user
        return self.collection.is_owned_by(user) or user.has_perm(
            "main.delete_collectionrelation"
        )

    @override
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "collection": self.collection,
                "related_collection": self.related_collection,
                "item_relations_count": self.get_item_relations().count(),
            }
        )
        return context

    @override
    def form_valid(self, form):
        response = super().form_valid(form)
        self.get_item_relations().delete()
        return response

    @override
    def get_success_url(self):
        return self.collection.get_absolute_url()

    def get_item_relations(self):
        return ItemRelationModel.objects.filter(
            item__collection=self.collection,
            related_item__collection=self.related_collection,
        )
