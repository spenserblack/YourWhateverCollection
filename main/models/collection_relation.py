__all__ = ("CollectionRelation",)

from django.db import models
from django.utils.text import gettext_lazy as _

from .collection import Collection


class CollectionRelation(models.Model):
    """
    Implements the many-to-many relationship between two collections.
    """

    NAME_LENGTH = 64

    left = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        verbose_name=_("left"),
        related_name="+",
        editable=False,
    )
    right = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        verbose_name=_("right"),
        related_name="+",
        editable=False,
    )

    left_name = models.CharField(
        _("left name"),
        max_length=NAME_LENGTH,
        blank=True,
        help_text=_("Optional name for the left side of the relationship."),
    )
    right_name = models.CharField(
        _("right name"),
        max_length=NAME_LENGTH,
        blank=True,
        help_text=_("Optional name for the right side of the relationship."),
    )

    @staticmethod
    def _name_or_default(name: str, collection: Collection):
        return name or collection.name

    def get_left_name(self):
        return self._name_or_default(self.left_name, self.left)

    def get_right_name(self):
        return self._name_or_default(self.right_name, self.right)

    def __str__(self):
        return f"{self.left.name} to {self.right.name}"

    class Meta:
        constraints = (
            models.UniqueConstraint(fields=("left", "right"), name="%(class)s_unique"),
        )
