"""
Views related to collections.
"""

__all__ = ("CollectionDetailView",)

from django.shortcuts import get_object_or_404
from django.views.generic.detail import DetailView

from ..models import Collection as CollectionModel


class CollectionDetailView(DetailView):
    model = CollectionModel
    context_object_name = "collection"

    def get_queryset(self):
        user = self.request.user
        base_qs = super().get_queryset()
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

    def get_object(self, queryset=None):
        if queryset is None:
            queryset = self.get_queryset()

        pks_and_slugs: list[tuple[int, str]] = self.kwargs["collections"]
        pk, slug = pks_and_slugs[-1]
        return get_object_or_404(queryset, pk=pk, slug=slug)
