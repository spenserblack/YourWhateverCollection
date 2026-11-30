"""
Views related to collections.
"""

__all__ = (
    "CollectionDetailView",
    "CollectionListView",
    "CollectionCreateView",
    "CollectionUpdateView",
    "CollectionDeleteView",
)

from typing import override

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.urls import reverse_lazy
from django.utils.text import slugify
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from ..forms import CollectionBrowseForm, CollectionForm
from ..models import Collection as CollectionModel
from ..models import Item as ItemModel


class _ViewCollectionMixin:
    model = CollectionModel

    def get_queryset(self):
        user = self.request.user
        base_qs: QuerySet[CollectionModel] = super().get_queryset()
        if user.has_perm("main.view_collection"):
            return base_qs
        # NOTE: All users should be able to view all public collections
        qs = base_qs.filter(visibility=self.model.VisibilityChoices.PUBLIC)
        # NOTE: Authenticated users can view their own collections, even if they're
        #       private.
        if user.is_authenticated:
            qs |= base_qs.filter(owners__pk=user.pk)
        return qs


class CollectionListView(_ViewCollectionMixin, ListView):
    context_object_name = "collections"
    browse_form_class = CollectionBrowseForm
    browse_form_prefix = "browse"

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        if request.GET:
            self.browse_form = self.browse_form_class(
                request.GET, prefix=self.browse_form_prefix
            )
            self.use_browse_form = self.browse_form.is_valid()
        else:
            self.browse_form = self.browse_form_class(prefix=self.browse_form_prefix)
            self.use_browse_form = False

    def get_queryset(self):
        qs = super().get_queryset()
        if self.use_browse_form:
            return self.browse_form.get_queryset(qs)
        return qs

    @override
    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context["browse_form"] = self.browse_form
        return context


class CollectionDetailView(_ViewCollectionMixin, DetailView):
    context_object_name = "collection"
    query_pk_and_slug = True

    # NOTE: If the user has been given permissions, just show all related collections.
    #       This might result in some strange behavior if the user is given delete
    #       permissions, but not view permissions.
    _related_collection_perms = (
        "main.view_collection",
        "main.delete_collectionrelation",
    )

    def get_items(self, collection: CollectionModel):
        user = self.request.user
        # TODO: Either use same ownership strategy as collections, or make sure to
        #       document that collection owners can see private items. Or should the
        #       visibility field just be completely removed from items, relying on
        #       collection visibility?
        #
        #       Overall, the TODO is to just figure out *what* to do.
        if collection.is_owned_by(user) or user.has_perm("main.view_item"):
            return collection.items.all()
        return collection.items.filter(visibility=ItemModel.VisibilityChoices.PUBLIC)

    def get_related_collections(self, collection: CollectionModel):
        user = self.request.user

        if any(user.has_perm(perm) for perm in self._related_collection_perms):
            return collection.related.all()

        related = collection.related.filter(
            visibility=CollectionModel.VisibilityChoices.PUBLIC
        )
        if user.is_authenticated:
            related |= (
                collection.related.filter(
                    visibility=CollectionModel.VisibilityChoices.PRIVATE
                )
                & user.collections.all()
            )
        return related

    def get_reverse_related_collections(self, collection: CollectionModel):
        user = self.request.user

        if any(user.has_perm(perm) for perm in self._related_collection_perms):
            return collection.reverse_related.all()

        related = collection.reverse_related.filter(
            visibility=CollectionModel.VisibilityChoices.PUBLIC
        )
        if user.is_authenticated:
            related |= (
                collection.reverse_related.filter(
                    visibility=CollectionModel.VisibilityChoices.PRIVATE
                )
                & user.collections.all()
            )
        return related

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context.update(
            {
                "owns_collection": user.is_authenticated
                and self.object in user.collections.all(),
                "items": self.get_items(self.object),
                "related_collections": self.get_related_collections(self.object),
                "reverse_related_collections": self.get_reverse_related_collections(
                    self.object
                ),
            }
        )
        return context


class CollectionCreateView(LoginRequiredMixin, CreateView):
    model = CollectionModel
    form_class = CollectionForm

    @override
    def form_valid(self, form: CollectionForm):
        form.instance.slug = slugify(form.instance.name)
        form.instance.created_by = self.request.user
        form.instance.last_updated_by = self.request.user
        response = super().form_valid(form)
        # NOTE: Model should exist before m2m relation is added.
        form.instance.owners.add(self.request.user)
        return response


class CollectionUpdateView(LoginRequiredMixin, UpdateView):
    model = CollectionModel
    form_class = CollectionForm
    context_object_name = "collection"
    query_pk_and_slug = True

    @override
    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return self.model.objects.none()
        base_qs: QuerySet[CollectionModel] = super().get_queryset()
        if user.has_perm("main.change_collection"):
            return base_qs
        # NOTE: Authenticated users can edit their own collections.
        return base_qs.filter(owners__pk=user.pk)

    @override
    def form_valid(self, form: CollectionForm):
        form.instance.last_updated_by = self.request.user
        return super().form_valid(form)


class CollectionDeleteView(LoginRequiredMixin, DeleteView):
    model = CollectionModel
    context_object_name = "collection"
    query_pk_and_slug = True
    success_url = reverse_lazy("main:collection-list")

    @override
    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return self.model.objects.none()
        base_qs: QuerySet[CollectionModel] = super().get_queryset()
        if user.has_perm("main.delete_collection"):
            return base_qs
        # NOTE: Authenticated users can delete their own collections.
        return base_qs.filter(owners__pk=user.pk)
