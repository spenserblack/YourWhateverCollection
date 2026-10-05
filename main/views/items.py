__all__ = ("ItemCreateView", "ItemDetailView")

from typing import Any, override

from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.forms import ModelForm
from django.http import HttpResponseNotFound
from django.shortcuts import get_object_or_404, redirect
from django.utils.text import slugify
from django.views import View
from django.views.generic import TemplateView

from ..forms import ItemForm
from ..models import Collection as CollectionModel
from ..models import Item as ItemModel


class ItemCreateView(UserPassesTestMixin, TemplateView):
    model = ItemModel
    form_class = ItemForm

    template_name = "main/item_form.html"

    collection_pk_kwarg = "collection__pk"
    collection_slug_kwarg = "collection__slug"
    collection_context_object_name = "collection"

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.collection = get_object_or_404(
            CollectionModel.objects.prefetch_related("stat_definitions"),
            pk=kwargs[self.collection_pk_kwarg],
            slug=kwargs[self.collection_slug_kwarg],
        )

    @override
    def test_func(self):
        user = self.request.user
        return (
            user.is_authenticated and user in self.collection.owners.all()
        ) or user.has_perm("main.add_item")

    @override
    def get(self, request, *args, **kwargs):
        self.main_form = self.get_main_form()
        self.stat_forms = self.get_stat_forms()
        return super().get(request, *args, **kwargs)

    @override
    def post(self, request, *args, **kwargs):
        self.main_form = self.get_main_form(request.POST)
        self.stat_forms = self.get_stat_forms(request.POST)
        # NOTE: While `all` returns True if the iterable is empty, we'll be explicit.
        # NOTE: We do *not* short-circuit the boolean logic intentionally, to allow all
        #       forms to be validated and generate all form errors at once.
        is_valid = self.main_form.is_valid()
        for form in self.stat_forms:
            is_valid = form.is_valid() and is_valid
        if not is_valid:
            return self.render_to_response(self.get_context_data())
        self.main_form.instance.collection = self.collection
        self.main_form.instance.slug = slugify(self.main_form.instance.name)
        self.main_form.instance.created_by = request.user
        self.main_form.instance.last_updated_by = request.user
        item = self.main_form.save()
        for form in self.stat_forms:
            form.instance.item = item
            form.save()
        messages.success(request, f"Created {item}!")
        return redirect(item)

    def get_main_form(self, *args, prefix: str | None = None, **kwargs):
        if prefix is None:
            prefix = "main"
        return self.form_class(*args, prefix=prefix, **kwargs)

    def get_stat_forms(self, *args, **kwargs) -> list[ModelForm]:
        return self.collection.get_stat_forms(*args, **kwargs)

    @override
    def get_context_data(self, **kwargs):
        context: dict[str, Any] = super().get_context_data(**kwargs)
        context.update(
            {
                "main_form": self.main_form,
                "stat_forms": self.stat_forms,
                self.collection_context_object_name: self.collection,
            }
        )
        return context


class ItemDetailView(View):
    def get(self, request, *args, **kwargs):
        return HttpResponseNotFound("TODO")
