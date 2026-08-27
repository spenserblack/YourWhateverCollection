__all__ = ("StatDefinition",)
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from .collection import Collection


class StatDefinition(models.Model):
    collection = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        verbose_name=_("collection"),
        related_name="stat_definitions",
        related_query_name="stat_definition",
    )

    label = models.CharField(_("label"), max_length=31)
    description = models.CharField(_("description"), max_length=100, blank=True)
    help_text = models.CharField(_("help text"), max_length=100, blank=True)

    class KindChoices(models.TextChoices):
        SMALL_TEXT = "small-text", _("small text")
        LARGE_TEXT = "large-text", _("large text")
        INTEGER = "integer", _("whole number")
        FIVE_STAR_RATING = "five-star", _("five star rating")
        DATE = "date", _("date")
        TIME = "time", _("time")
        DATETIME = "datetime", _("datetime")
        URL = "url", _("URL")

    kind = models.CharField(
        _("type"),
        max_length=max(len(value) for value in KindChoices.values),
        choices=KindChoices.choices,
        help_text=_("Select how the stat should be rendered."),
    )

    order_validators = [MinValueValidator(1)]
    order = models.PositiveIntegerField(
        _("order"),
        validators=order_validators,
        help_text=_(
            "Set the order that stats should appear in. Two stats cannot have the same order."
        ),
    )

    def __str__(self):
        return self.label

    class Meta:
        ordering = ["collection__name", "order"]
        constraints = [
            models.UniqueConstraint(
                fields=["collection", "label"], name="unique_%(class)s_label"
            ),
            models.UniqueConstraint(
                fields=["collection", "order"], name="unique_%(class)s_order"
            ),
        ]
