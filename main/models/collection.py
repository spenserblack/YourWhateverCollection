__all__ = ("Collection",)

from django.db import models
from django.urls import reverse
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from ..utils.functional import identity
from .shared import BaseVisibilityChoices
from .user import User


def default_item_name():
    return gettext("item")


def default_item_name_plural():
    return gettext("items")


class Collection(models.Model):
    ORDERABLE_FIELDS = (
        ("name", _("Name")),
        ("created_at", _("Created at")),
        ("last_updated_at", _("Last updated at")),
    )
    DEFAULT_ORDER_FIELD = "name"

    parent_item = models.ForeignKey(
        "Item",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_("parent item"),
        related_name="subcollections",
        related_query_name="subcollection",
    )

    NAME_LENGTH = 100
    name = models.CharField(_("name"), max_length=NAME_LENGTH, unique=True)
    slug = models.SlugField(_("slug"), max_length=NAME_LENGTH, unique=True)

    item_name = models.CharField(
        _("item name"),
        max_length=32,
        default=default_item_name,
        help_text=_("What are items in this collection called?"),
    )
    item_name_plural = models.CharField(
        _("plural item name"),
        max_length=32,
        default=default_item_name_plural,
        help_text=_("What is a group of items in this collection called?"),
    )

    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        verbose_name=_("created by"),
        related_name="created_collections",
        related_query_name="created_collection",
    )
    last_updated_at = models.DateTimeField(_("last updated at"), auto_now=True)
    last_updated_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        verbose_name=_("last updated by"),
        related_name="+",
    )

    VisibilityChoices = BaseVisibilityChoices

    visibility = models.CharField(
        _("visibility"),
        max_length=max(len(value) for value in VisibilityChoices.values),
        choices=VisibilityChoices.choices,
        help_text=_(
            "Who can see the collection. Hint: it's a good idea to set a work-in-progress to private."
        ),
    )

    def _upwards_relations_iter(self, on_collection=None, on_item=None):
        """
        Returns an iterator from (and including) this collection and its parent item, up
        to the top non-null collection.

        ``on_collection`` will be called on a ``Collection``, and ``on_item`` will be
        called on an ``Item``.
        """
        if on_collection is None:
            on_collection = identity
        if on_item is None:
            on_item = identity
        # NOTE: This will result in infinite looping if there is a circular relation.
        # TODO: Detect circular relations (maybe lazily do it by depth) and return early
        #       or raise an exception?
        collection: Collection = self
        while True:
            yield on_collection(collection)
            parent_item = collection.parent_item
            if parent_item is None:
                return
            yield on_item(parent_item)
            collection = collection = parent_item.collection

    @staticmethod
    def _stringify_collection(collection):
        return collection.name

    @staticmethod
    def _stringify_item(item):
        return item.name

    def as_path(self, sep=" / "):
        """
        Returns the collection name as a path from the top collection to this
        collection, separated by ``sep``.

        Ideally, this should not be called repeatedly.
        """
        upwards_segments = self._upwards_relations_iter(
            self._stringify_collection, self._stringify_item
        )
        return sep.join(
            str(collection) for collection in reversed(list(upwards_segments))
        )

    def get_absolute_url_kwargs(self):
        return {"pk": self.pk, "slug": self.slug}

    def get_relative_url_kwargs(self):
        kwargs = self.get_absolute_url_kwargs()
        if self.parent_item is not None:
            kwargs.update(
                {
                    "parent_item__pk": self.parent_item.pk,
                    "parent_item__slug": self.parent_item.slug,
                    "parent_item__collection__pk": self.parent_item.collection.pk,
                    "parent_item__collection__slug": self.parent_item.collection.slug,
                }
            )
        return kwargs

    def get_absolute_url(self):
        return reverse("main:collection-detail", kwargs=self.get_absolute_url_kwargs())

    def get_relative_url(self):
        """
        This provides an alternative to the absolute URL. It is less efficient, but more
        descriptive, including the parent content in the URL.
        """
        return reverse("main:collection-detail", kwargs=self.get_relative_url_kwargs())

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("name",)
