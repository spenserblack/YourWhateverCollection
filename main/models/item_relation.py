__all__ = ("ItemRelation",)

from django.db import models
from django.utils.text import gettext_lazy as _

from .item import Item


class ItemRelation(models.Model):
    """
    Implements the many-to-many relationship between two items.
    """

    NAME_LENGTH = 64

    item = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        verbose_name=_("item"),
        related_name="relations",
        related_query_name="relation",
    )
    related_item = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        verbose_name=_("related item"),
        related_name="+",
    )

    # NOTE: For example, the relation between an actor and a movie might be "supporting actor".
    relationship_name = models.CharField(
        _("relationship name"),
        max_length=NAME_LENGTH,
        blank=True,
        help_text=_("Optional name for this relationship."),
    )
    reverse_relationship_name = models.CharField(
        _("reverse relationship name"),
        max_length=NAME_LENGTH,
        blank=True,
        help_text=_("Optional name for the right side of the relationship."),
    )

    def __str__(self):
        return self.relationship_name or f"{self.item.name}:{self.related_item.name}"

    class Meta:
        verbose_name = _("item relation")
        verbose_name_plural = _("item relations")
