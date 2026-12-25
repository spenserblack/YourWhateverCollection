__all__ = ("Item",)

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from .collection import Collection
from .shared import BaseVisibilityChoices
from .user import User


class Item(models.Model):
    collection = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        verbose_name=_("collection"),
        related_name="items",
        related_query_name="item",
    )
    related = models.ManyToManyField(
        "self",
        through="ItemRelation",
        verbose_name=_("related items"),
        blank=True,
        help_text=_(
            "Items belonging to other collections that are related to this item. For example, a collection of actors is relevant to movie item."
        ),
    )

    NAME_LENGTH = 100
    name = models.CharField(_("name"), max_length=NAME_LENGTH, unique=True)
    slug = models.SlugField(_("slug"), max_length=NAME_LENGTH, unique=True)

    owners = models.ManyToManyField(
        User, verbose_name=_("owners"), related_name="items"
    )

    def is_owned_by(self, user: AbstractUser):
        return isinstance(user, User) and user in self.owners.all()

    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        verbose_name=_("created by"),
        related_name="created_items",
        related_query_name="created_item",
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
            "Who can see the item. Hint: it's a good idea to set a work-in-progress to private."
        ),
    )

    def get_absolute_url(self):
        return reverse(
            "main:item-detail",
            kwargs={
                "collection__pk": self.collection.pk,
                "collection__slug": self.collection.slug,
                "pk": self.pk,
                "slug": self.slug,
            },
        )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _("item")
        verbose_name_plural = _("items")
