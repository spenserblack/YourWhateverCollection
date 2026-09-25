"""
Views related to collections.
"""

__all__ = (
    "CollectionDetailView",
    "CollectionListView",
    "CollectionCreateView",
    "CollectionUpdateView",
)

from typing import override

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.utils.text import slugify
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from ..forms import CollectionBrowseForm, CollectionForm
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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context["owns_collection"] = (
            user.is_authenticated and self.object in user.collections.all()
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
