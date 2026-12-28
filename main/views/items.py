__all__ = ("ItemCreateView", "ItemDetailView", "ItemUpdateView", "ItemDeleteView")

from collections.abc import Generator, Iterable
from typing import Any, override

from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models import Prefetch
from django.forms import ModelForm
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext
from django.views.generic import DeleteView, DetailView, TemplateView

from ..forms import ItemForm
from ..models import Collection as CollectionModel
from ..models import Item as ItemModel
from ..models import Stat as StatModel


class _ItemFormView(TemplateView):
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
            return self.forms_invalid(self.main_form, self.stat_forms)
        return self.forms_valid(self.main_form, self.stat_forms)

    def forms_valid(
        self, main_form: ItemForm, stat_forms: Iterable[ModelForm]
    ) -> HttpResponse:
        raise NotImplementedError("forms_valid must be overridden.")

    def forms_invalid(self, main_form: ItemForm, stat_forms: Iterable[ModelForm]):
        return self.render_to_response(self.get_context_data())

    def get_main_form(
        self,
        *args,
        prefix: str | None = None,
        instance: ItemModel | None = None,
        **kwargs,
    ):
        if prefix is None:
            prefix = "main"
        if instance is None:
            instance = self.get_main_instance()
        return self.form_class(*args, prefix=prefix, instance=instance, **kwargs)

    def get_stat_forms(self, *args, **kwargs) -> list[ModelForm]:
        return self.collection.get_stat_forms(*args, **kwargs)

    def get_main_instance(self) -> ItemModel | None:
        return None

    def get_success_message(self, item: ItemModel) -> str:
        raise NotImplementedError("get_success_message must be overridden")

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


class ItemCreateView(UserPassesTestMixin, _ItemFormView):

    @override
    def test_func(self):
        user = self.request.user
        return self.collection.is_owned_by(user) or user.has_perm("main.add_item")

    @override
    def get_success_message(self, item: ItemModel):
        return gettext("Created %(item)s!") % {"item": item}

    @override
    def forms_valid(self, main_form: ItemForm, stat_forms: Iterable[ModelForm]):
        user = self.request.user
        main_form.instance.collection = self.collection
        main_form.instance.slug = slugify(main_form.instance.name)
        main_form.instance.created_by = user
        main_form.instance.last_updated_by = user
        item = main_form.save()
        for form in stat_forms:
            form.instance.item = item
            form.save()
        response = redirect(item)
        main_form.instance.owners.add(user)
        messages.success(self.request, self.get_success_message(item))
        self.collection.items_updated_at = timezone.now()
        self.collection.save(update_fields=("items_updated_at",))
        return response


class ItemDetailView(UserPassesTestMixin, DetailView):
    model = ItemModel
    query_pk_and_slug = True
    context_object_name = "item"

    collection_pk_kwarg = "collection__pk"
    collection_slug_kwarg = "collection__slug"
    collection_context_object_name = "collection"

    object: ItemModel

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.collection = get_object_or_404(
            CollectionModel,
            pk=kwargs[self.collection_pk_kwarg],
            slug=kwargs[self.collection_slug_kwarg],
        )

    @override
    def test_func(self):
        user = self.request.user
        return (
            self.collection.is_public()
            or self.collection.is_owned_by(user)
            or user.has_perm("main.view_item")
        )

    _STAT_REVERSE_RELATIONS = [
        f"stats__{relation}" for relation in StatModel.reverse_relation_names
    ]

    @override
    def get_queryset(self):
        base_qs = super().get_queryset().filter(collection=self.collection)
        user = self.request.user
        if user.has_perm("main.view_item"):
            return base_qs
        qs = base_qs.filter(visibility=ItemModel.VisibilityChoices.PUBLIC)
        if user.is_authenticated:
            qs |= base_qs.filter(owners__pk=user.pk)
        return qs.select_related("collection").prefetch_related(
            "collection__stat_definitions",
            "stats",
            "stats__definition",
            *self._STAT_REVERSE_RELATIONS,
        )

    @override
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        is_owner = self.collection.is_owned_by(user)
        context.update(
            {
                "has_change_perm": is_owner or user.has_perm("main.change_item"),
                "has_delete_perm": is_owner or user.has_perm("main.delete_item"),
                "has_add_relation_perm": is_owner
                or user.has_perm("main.add_itemrelation"),
                "has_delete_relation_perm": is_owner
                or user.has_perm("main.delete_itemrelation"),
                "stats": list(self._get_stats()),
                "relations": self._get_relations(),
            }
        )
        return context

    def _get_stats(self) -> Generator[tuple[str, Any | None], Any, None]:
        definitions = self.object.collection.stat_definitions.all()
        value_map: dict[int, Any] = {
            stat.definition.pk: stat.get_reverse_relation_value
            for stat in self.object.stats.all()
        }
        for definition in definitions:
            label: str = definition.label
            value = value_map.get(definition.pk)
            yield (label, value)

    def _get_relations(self):
        user = self.request.user
        prefetch_queryset = self.object.related.filter(
            visibility=ItemModel.VisibilityChoices.PUBLIC
        )
        if user.is_authenticated:
            prefetch_queryset |= user.items.all() & self.object.related.all()
        return self.object.collection.related.all().prefetch_related(
            Prefetch("items", queryset=prefetch_queryset, to_attr="visible_items")
        )


class ItemUpdateView(UserPassesTestMixin, _ItemFormView):
    pk_kwarg = "pk"
    slug_kwarg = "slug"
    context_object_name = "item"

    @override
    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        return super().get(request, *args, **kwargs)

    @override
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        return super().post(request, *args, **kwargs)

    @override
    def test_func(self):
        user = self.request.user
        return self.collection.is_owned_by(user) or user.has_perm("main.change_item")

    def get_object(self, queryset=None) -> ItemModel:
        if queryset is None:
            queryset = self.get_queryset()
        return get_object_or_404(
            queryset, pk=self.kwargs[self.pk_kwarg], slug=self.kwargs[self.slug_kwarg]
        )

    def get_queryset(self):
        return self.collection.items.all()

    @override
    def get_main_instance(self):
        return self.object

    def get_stat_forms(self, *args, **kwargs) -> list[ModelForm]:
        instances = [stat.get_subclass() for stat in self.object.stats.all()]
        return self.collection.get_stat_forms(*args, instances=instances, **kwargs)

    @override
    def get_success_message(self, item: ItemModel):
        return gettext("Updated %(item)s!") % {"item": item}

    @override
    def forms_valid(self, main_form: ItemForm, stat_forms: Iterable[ModelForm]):
        main_form.instance.last_updated_by = self.request.user
        item = main_form.save()
        for form in stat_forms:
            form.instance.item = item
            form.save()
        messages.success(self.request, self.get_success_message(item))
        self.collection.items_updated_at = timezone.now()
        self.collection.save(update_fields=("items_updated_at",))
        return redirect(item)

    @override
    def get_context_data(self, **kwargs):
        context: dict[str, Any] = super().get_context_data(**kwargs)
        context[self.context_object_name] = self.object
        return context


class ItemDeleteView(UserPassesTestMixin, DeleteView):
    model = ItemModel
    query_pk_and_slug = True
    context_object_name = "item"

    collection_pk_kwarg = "collection__pk"
    collection_slug_kwarg = "collection__slug"
    collection_context_object_name = "collection"

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.collection = get_object_or_404(
            CollectionModel,
            pk=kwargs[self.collection_pk_kwarg],
            slug=kwargs[self.collection_slug_kwarg],
        )

    @override
    def test_func(self):
        user = self.request.user
        return self.collection.is_owned_by(user) or user.has_perm("main.delete_item")

    @override
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["collection"] = self.collection
        return context

    @override
    def form_valid(self, form):
        response = super().form_valid(form)
        self.collection.items_updated_at = timezone.now()
        self.collection.save(update_fields=("items_updated_at",))
        return response

    @override
    def get_success_url(self):
        return self.collection.get_absolute_url()
