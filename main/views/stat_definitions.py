__all__ = (
    "StatDefinitionCreateView",
    "StatDefinitionUpdateView",
    "StatDefinitionDeleteView",
)

from typing import override

from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DeleteView, UpdateView

from ..forms import StatDefinitionForm
from ..models import Collection as CollectionModel
from ..models import StatDefinition as StatDefinitionModel


class _WithCollectionMixin:
    collection_pk_kwarg = "collection__pk"
    collection_slug_kwarg = "collection__slug"
    collection_object_name = "collection"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.collection = get_object_or_404(
            CollectionModel,
            pk=kwargs[self.collection_pk_kwarg],
            slug=kwargs[self.collection_slug_kwarg],
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context[self.collection_object_name] = self.collection
        return context


class StatDefinitionCreateView(
    _WithCollectionMixin, SuccessMessageMixin, UserPassesTestMixin, CreateView
):
    model = StatDefinitionModel
    form_class = StatDefinitionForm
    context_object_name = "stat_definition"
    success_message = _("Stat %(label)s successfully added.")

    @override
    def test_func(self):
        user = self.request.user
        return (
            user.is_authenticated and self.collection in user.collections.all()
        ) or user.has_perm("main.add_statdefinition")

    @override
    def form_valid(self, form: StatDefinitionForm):
        form.instance.collection = self.collection
        return super().form_valid(form)

    @override
    def get_success_url(self):
        return self.collection.get_absolute_url()


class StatDefinitionUpdateView(
    _WithCollectionMixin, SuccessMessageMixin, UserPassesTestMixin, UpdateView
):
    model = StatDefinitionModel
    form_class = StatDefinitionForm
    context_object_name = "stat_definition"
    success_message = _("Stat %(label)s successfully updated.")

    @override
    def test_func(self):
        user = self.request.user
        return (
            user.is_authenticated and self.collection in user.collections.all()
        ) or user.has_perm("main.change_statdefinition")

    @override
    def get_success_url(self):
        return self.collection.get_absolute_url()


class StatDefinitionDeleteView(
    _WithCollectionMixin, SuccessMessageMixin, UserPassesTestMixin, DeleteView
):
    model = StatDefinitionModel
    success_message = _("Stat definition successfully deleted.")

    @override
    def test_func(self):
        user = self.request.user
        return (
            user.is_authenticated and self.collection in user.collections.all()
        ) or user.has_perm("main.delete_statdefinition")

    @override
    def get_success_url(self):
        return self.collection.get_absolute_url()
