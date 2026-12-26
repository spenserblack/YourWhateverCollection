__all__ = ("Collection",)

from collections.abc import Iterable

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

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

    related = models.ManyToManyField(
        "self",
        through="CollectionRelation",
        through_fields=("collection", "related_collection"),
        verbose_name=_("related collections"),
        blank=True,
        help_text=_(
            "Collections that are relevant to items this collection. For example, a collection of actors is relevant to items within a collection of movies."
        ),
    )
    reverse_related = models.ManyToManyField(
        "self",
        through="CollectionRelation",
        through_fields=("related_collection", "collection"),
        verbose_name=_("reverse related collections"),
        blank=True,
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

    owners = models.ManyToManyField(
        User, verbose_name=_("owners"), related_name="collections"
    )

    def is_owned_by(self, user: AbstractUser):
        return isinstance(user, User) and user in self.owners.all()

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

    items_updated_at = models.DateTimeField(
        _("items updated at"),
        null=True,
        blank=True,
        editable=False,
        help_text=_(
            "The last time this collection's items have been created, updated, or deleted."
        ),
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

    def is_public(self):
        return self.visibility == self.VisibilityChoices.PUBLIC

    def is_private(self):
        return self.visibility == self.VisibilityChoices.PRIVATE

    _FORBIDDEN_STAT_FORM_KWARGS = ("prefix", "instance")

    def get_stat_forms(self, *args, instances: Iterable | None = None, **kwargs):
        """
        Uses the stat definitions associated with this collection to generate forms for
        an item.

        All arguments are passed to the form, except a kwarg called ``prefix``, which
        will raise an error.

        ``instances`` should be an iterable of concrete stat instances. These will be
        used for form instances.
        """
        for forbidden_kwarg in self._FORBIDDEN_STAT_FORM_KWARGS:
            if forbidden_kwarg in kwargs:
                raise ValueError(
                    f"`{forbidden_kwarg}` is not an allowed kwarg for this method."
                )

        # NOTE: Maps stat definition PKs to instances.
        instance_map = (
            {instance.definition.pk: instance for instance in instances}
            if instances is not None
            else {}
        )

        return [
            stat_definition.as_form(
                *args, **{**kwargs, "instance": instance_map.get(stat_definition.pk)}
            )
            for stat_definition in self.stat_definitions.all()
        ]

    def get_absolute_url_kwargs(self):
        return {"pk": self.pk, "slug": self.slug}

    def get_absolute_url(self):
        return reverse("main:collection-detail", kwargs=self.get_absolute_url_kwargs())

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _("collection")
        verbose_name_plural = _("collections")
        ordering = ("name",)
