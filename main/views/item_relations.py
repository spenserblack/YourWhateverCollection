"""
Views related to relations betweeen items.
"""

__all__ = ("ItemRelationCreateView", "ItemRelationDeleteView")

from typing import override

from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView

from ..forms import ItemRelationConfirmDelete, item_relation_form_factory
from ..models import Collection as CollectionModel
from ..models import Item as ItemModel
from ..models import ItemRelation as ItemRelationModel


# TODO: Update permissions to use item ownership
class ItemRelationCreateView(UserPassesTestMixin, SuccessMessageMixin, CreateView):
    model = ItemRelationModel

    success_message = "Created a relationship between %(left)s and %(right)s"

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
        self.collection = get_object_or_404(
            CollectionModel.objects.all().prefetch_related("items"),
            pk=kwargs[self.collection_pk_kwarg],
            slug=kwargs[self.collection_slug_kwarg],
        )

        item_pk = kwargs.get(self.item_pk_kwarg)
        item_slug = kwargs.get(self.item_slug_kwarg)
        self.item = get_object_or_404(
            ItemModel,
            collection__pk=kwargs[self.collection_pk_kwarg],
            collection__slug=kwargs[self.collection_slug_kwarg],
            pk=kwargs[self.item_pk_kwarg],
            slug=kwargs[self.item_slug_kwarg],
        )
        if item_pk is not None and item_slug is not None:
            self.item: ItemModel | None = get_object_or_404(
                self.collection.items.all(),
                pk=kwargs[self.item_pk_kwarg],
                slug=kwargs[self.item_slug_kwarg],
            )
        else:
            self.item = None

        self.related_collection: CollectionModel = get_object_or_404(
            self.collection.related.all(),
            pk=kwargs[self.related_collection_pk_kwarg],
            slug=kwargs[self.related_collection_slug_kwarg],
        )

    @override
    def test_func(self):
        user = self.request.user
        return (
            self.collection.is_owned_by(user)
            and self.related_collection.is_owned_by(user)
        ) or user.has_perm("main.add_itemrelation")

    @override
    def get_form_class(self):
        return item_relation_form_factory(
            self.request.user, self.collection, self.related_collection
        )

    @override
    def get_initial(self):
        initial = super().get_initial()
        if self.item is not None:
            initial["left"] = self.item
        return initial

    @override
    def get_success_url(self):
        return self.object.left.get_absolute_url()


class ItemRelationDeleteView(UserPassesTestMixin, SuccessMessageMixin, DeleteView):
    model = ItemRelationModel
    form_class = ItemRelationConfirmDelete

    success_url = reverse_lazy("main:index")
    success_message = "Removed relationship."

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        item_queryset = ItemModel.objects.all().select_related("collection")
        self.left_item = get_object_or_404(
            item_queryset, pk=kwargs["left__pk"], slug=kwargs["left__slug"]
        )
        self.right_item = get_object_or_404(
            item_queryset, pk=kwargs["right__pk"], slug=kwargs["right__slug"]
        )

    @override
    def get_object(self, queryset=None):
        if queryset is None:
            queryset = self.get_queryset()
        return get_object_or_404(queryset, left=self.left_item, right=self.right_item)

    @override
    def test_func(self):
        user = self.request.user
        return (
            self.left_item.collection.is_owned_by(user)
            and self.right_item.collection.is_owned_by(user)
        ) or user.has_perm("main.delete_itemrelation")

    @override
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"left": self.left_item, "right": self.right_item})
        return context

    @override
    def get_form(self, *args, **kwargs):
        # NOTE: We cache the form object to use for redirects.
        self._form: ItemRelationConfirmDelete = super().get_form(*args, **kwargs)
        return self._form

    @override
    def get_initial(self):
        return {"next": self.request.GET.get("next")}

    @override
    def get_success_url(self):
        return self._form.redirect_url() or self.success_url
