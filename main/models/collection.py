__all__ = ("Collection",)

from django.db import models
from django.urls import reverse
from django.utils.functional import cached_property
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from .shared import BaseVisibilityChoices
from .user import User


def default_item_name():
    return gettext("item")


def default_item_name_plural():
    return gettext("items")


class Collection(models.Model):
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("parent collection"),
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

    def _upwards_relations_iter(self):
        """
        Returns an iterator from (and including) this collection, up to the top non-null
        collection.
        """
        collection: Collection = self
        while collection is not None:
            yield collection
            collection = collection.parent

    @cached_property
    def upwards_relations(self):
        """
        Returns a list from (and including) this collection, up to the top non-null
        collection.
        """
        return list(self._upwards_relations_iter())

    @cached_property
    def downwards_relations(self):
        """
        Returns a list from the top collection down to (and including) this collection.
        """
        return list(reversed(self.upwards_relations))

    def as_path(self, sep=" / "):
        """
        Returns the collection name as a path from the top collection to this
        collection, separated by ``sep``.
        """
        return sep.join(str(collection) for collection in self.downwards_relations)

    def get_absolute_url(self):
        collections = [
            (collection.pk, collection.slug) for collection in self.downwards_relations
        ]
        return reverse("main:collection-detail", kwargs={"collections": collections})

    def __str__(self):
        return self.name
