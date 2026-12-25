__all__ = "Stat"

from datetime import date, datetime, time
from decimal import Decimal

from django.db import models
from django.utils.translation import gettext_lazy as _

from .item import Item
from .stat_definition import StatDefinition

_KIND_TO_REVERSE_RELATION = {
    StatDefinition.KindChoices.SMALL_TEXT: "small_text",
    StatDefinition.KindChoices.LARGE_TEXT: "large_text",
    StatDefinition.KindChoices.INTEGER: "integer",
    StatDefinition.KindChoices.FIVE_STAR_RATING: "five_star_rating",
    StatDefinition.KindChoices.DATE: "date",
    StatDefinition.KindChoices.TIME: "time",
    StatDefinition.KindChoices.DATETIME: "datetime",
    StatDefinition.KindChoices.URL: "url",
}


class Stat(models.Model):
    """
    This model doesn't contain any visible values, but acts as the "glue" between
    generic definitions (``StatDefinition``) and models that contain concrete values.

    The field ``reverse_relation_names`` collects the names of all reverse relations,
    which can be used for pre-fetching or for other purposes.
    """

    definition = models.ForeignKey(
        StatDefinition,
        on_delete=models.CASCADE,
        verbose_name=_("definition"),
        related_name="+",
    )

    item = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        verbose_name=_("item"),
        related_name="stats",
        related_query_name="stat",
    )

    KindChoices = StatDefinition.KindChoices

    @property
    def kind(self):
        return self.definition.kind

    def _unknown_kind_error(self):
        return NotImplementedError(f"unknown kind {self.kind}")

    def get_subclass(self):
        """
        Gets the subclass containing this stat's actual value.
        """
        try:
            subclass = getattr(self, self.get_reverse_relation_name())
        except AttributeError as exc:
            raise self._unknown_kind_error() from exc
        return subclass

    def get_reverse_relation_name(self):
        """
        Gets the name of the reverse relation.
        """
        kind = self.KindChoices(self.kind)
        try:
            return _KIND_TO_REVERSE_RELATION[kind]
        except KeyError as exc:
            raise self._unknown_kind_error() from exc

    def get_reverse_relation_value(
        self,
    ) -> int | Decimal | str | date | time | datetime | None:
        """
        Gets the value stored by the reverse relation.
        """
        reverse_relation = self.get_subclass()
        return reverse_relation.value

    reverse_relation_names = set(_KIND_TO_REVERSE_RELATION.values())

    class Meta:
        verbose_name = _("stat")
        verbose_name_plural = _("stats")
        ordering = ["item__name", "definition__order"]
        constraints = [
            models.UniqueConstraint(
                fields=["definition", "item"], name="unique_%(class)s"
            )
        ]
