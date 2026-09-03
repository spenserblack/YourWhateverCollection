"""
Views related to collections.
"""

__all__ = ("CollectionDetailView", "CollectionListView")

from django.db.models import QuerySet
from django.views.generic import DetailView, ListView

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
