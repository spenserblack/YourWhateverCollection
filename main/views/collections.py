"""
Views related to collections.
"""

__all__ = ("CollectionDetailView", "CollectionListView")

from django.db.models import QuerySet
from django.shortcuts import get_object_or_404
from django.views.generic import DetailView, ListView

from ..models import Collection as CollectionModel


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
        # TODO: Support multiple owners?
        if user.is_authenticated:
            qs |= base_qs.filter(created_by=user)
        return qs


class CollectionListView(_ViewCollectionMixin, ListView):
    context_object_name = "collections"

    def get_queryset(self):
        # NOTE: We only want to show top-level collections. Subcollections can be shown
        #       in the details page.
        return super().get_queryset().filter(parent__isnull=True)


class CollectionDetailView(_ViewCollectionMixin, DetailView):
    context_object_name = "collection"

    def get_object(self, queryset=None):
        if queryset is None:
            queryset = self.get_queryset()

        pks_and_slugs: list[tuple[int, str]] = self.kwargs["collections"]
        pk, slug = pks_and_slugs[-1]
        return get_object_or_404(queryset, pk=pk, slug=slug)
