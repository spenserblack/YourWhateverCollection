"""
Views related to collections.
"""

__all__ = ("CollectionDetailView", "CollectionListView", "CollectionCreateView")

from typing import override

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.utils.text import slugify
from django.views.generic import CreateView, DetailView, ListView

from ..forms import CollectionForm
from ..models import Collection as CollectionModel


class _ViewCollectionMixin:
    model = CollectionModel

    def get_queryset(self):
        user = self.request.user
        base_qs: QuerySet[CollectionModel] = (
            super()
            .get_queryset()
            .select_related("parent_item", "parent_item__collection")
        )
        if user.has_perm("main.view_collection"):
            return base_qs
        # NOTE: All users should be able to view all public collections
        qs = base_qs.filter(visibility=self.model.VisibilityChoices.PUBLIC)
        # NOTE: Authenticated users can view their own collections, even if they're
        #       private.
        # TODO: Support multiple owners?
        if user.is_authenticated:
            qs |= base_qs.filter(created_by=user)
        return qs


class CollectionListView(_ViewCollectionMixin, ListView):
    context_object_name = "collections"

    def get_queryset(self):
        # NOTE: We only want to show top-level collections. Subcollections can be shown
        #       in the details page.
        return super().get_queryset().filter(parent_item__isnull=True)


class CollectionDetailView(_ViewCollectionMixin, DetailView):
    context_object_name = "collection"
    query_pk_and_slug = True


class CollectionCreateView(LoginRequiredMixin, CreateView):
    model = CollectionModel
    form_class = CollectionForm

    @override
    def form_valid(self, form: CollectionForm):
        form.instance.slug = slugify(form.instance.name)
        form.instance.created_by = self.request.user
        form.instance.last_updated_by = self.request.user
        return super().form_valid(form)
