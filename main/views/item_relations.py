"""
Views related to relations betweeen items.
"""

__all__ = ("ItemRelationCreateView", "ItemRelationDeleteView")

from typing import override

from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DeleteView

from ..forms import item_relation_form_factory
from ..models import Collection as CollectionModel
from ..models import Item as ItemModel
from ..models import ItemRelation as ItemRelationModel


class ItemRelationCreateView(UserPassesTestMixin, SuccessMessageMixin, CreateView):
    model = ItemRelationModel

    success_message = _("Created a relationship with %(related_item)s")

    collection_pk_kwarg = "collection__pk"
    collection_slug_kwarg = "collection__slug"
    collection_context_object_name = "collection"

    item_pk_kwarg = "item__pk"
    item_slug_kwarg = "item__slug"
    item_context_object_name = "item"

    related_collection_pk_kwarg = "related_collection__pk"
    related_collection_slug_kwarg = "related_collection__slug"
    related_collection_context_object_name = "related_collection"

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)

        self.item = get_object_or_404(
            ItemModel,
            collection__pk=kwargs[self.collection_pk_kwarg],
            collection__slug=kwargs[self.collection_slug_kwarg],
            pk=kwargs[self.item_pk_kwarg],
            slug=kwargs[self.item_slug_kwarg],
        )

        self.related_collection: CollectionModel = get_object_or_404(
            self.item.collection.related.all(),
            pk=kwargs[self.related_collection_pk_kwarg],
            slug=kwargs[self.related_collection_slug_kwarg],
        )

    @override
    def test_func(self):
        user = self.request.user
        return self.item.is_owned_by(user) or user.has_perm("main.add_itemrelation")

    @override
    def get_form_class(self):
        return item_relation_form_factory(self.request.user, self.related_collection)

    @override
    def form_valid(self, form):
        form.instance.item = self.item
        response = super().form_valid(form)
        if form.should_save_reverse():
            form.save_reverse()
        return response

    @override
    def get_success_url(self):
        return self.object.item.get_absolute_url()


class ItemRelationDeleteView(UserPassesTestMixin, SuccessMessageMixin, DeleteView):
    model = ItemRelationModel

    success_message = _("Removed relationship.")

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        item_queryset = ItemModel.objects.all().select_related("collection")
        self.item = get_object_or_404(
            item_queryset, pk=kwargs["item__pk"], slug=kwargs["item__slug"]
        )
        self.related_item = get_object_or_404(
            item_queryset,
            pk=kwargs["related_item__pk"],
            slug=kwargs["related_item__slug"],
        )

    @override
    def get_object(self, queryset=None):
        if queryset is None:
            queryset = self.get_queryset()
        return get_object_or_404(
            queryset, item=self.item, related_item=self.related_item
        )

    @override
    def test_func(self):
        user = self.request.user
        return self.item.is_owned_by(user) or user.has_perm("main.delete_itemrelation")

    @override
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"item": self.item, "related_item": self.related_item})
        return context

    @override
    def get_success_url(self):
        return self.item.get_absolute_url()
