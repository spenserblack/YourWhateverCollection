__all__ = ("CollectionRelation",)

from django.db import models
from django.utils.text import gettext_lazy as _

from .collection import Collection


class CollectionRelation(models.Model):
    """
    Implements the many-to-many relationship between two collections.
    """

    NAME_LENGTH = 64

    collection = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        verbose_name=_("collection"),
        related_name="+",
    )
    related_collection = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        verbose_name=_("related collection"),
        related_name="+",
    )

    relationship_name = models.CharField(
        _("relationship name"),
        max_length=NAME_LENGTH,
        blank=True,
        help_text=_("Optional name for the left side of the relationship."),
    )
    reverse_relationship_name = models.CharField(
        _("reverse relationship name"),
        max_length=NAME_LENGTH,
        blank=True,
        help_text=_("Optional name for the right side of the relationship."),
    )

    @staticmethod
    def _name_or_default(name: str, collection: Collection):
        return name or collection.name

    def get_left_name(self):
        return self._name_or_default(self.relationship_name, self.collection)

    def get_right_name(self):
        return self._name_or_default(
            self.reverse_relationship_name, self.related_collection
        )

    def __str__(self):
        return f"{self.collection.name} to {self.related_collection.name}"

    class Meta:
        verbose_name = _("collection relation")
        verbose_name_plural = _("collection relations")
        constraints = (
            models.UniqueConstraint(
                fields=("collection", "related_collection"), name="%(class)s_unique"
            ),
        )
