__all__ = ("ItemRelation",)

from django.db import models
from django.utils.text import gettext_lazy as _

from .item import Item


class ItemRelation(models.Model):
    """
    Implements the many-to-many relationship between two items.
    """

    NAME_LENGTH = 64

    left = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        verbose_name=_("left"),
        related_name="+",
        editable=False,
    )
    right = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        verbose_name=_("right"),
        related_name="+",
        editable=False,
    )

    # NOTE: For example, the relation between an actor and a movie might be "supporting actor".
    label = models.CharField(
        _("relation label"),
        max_length=48,
        blank=True,
        help_text=_("Optional label for this relationship."),
    )

    def __str__(self):
        return self.label or f"{self.left.name}:{self.right.name}"
