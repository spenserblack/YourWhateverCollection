__all__ = "StatFiveStarRating"
from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from .stat import Stat


class StatFiveStarRating(Stat):
    base = models.OneToOneField(
        Stat,
        on_delete=models.CASCADE,
        verbose_name=_("base"),
        primary_key=True,
        parent_link=True,
        related_name="five_star_rating",
    )

    value_validators = [
        MinValueValidator(Decimal("0.0")),
        MaxValueValidator(Decimal("5.0")),
    ]

    value = models.DecimalField(
        _("value"),
        max_digits=2,
        decimal_places=1,
        validators=value_validators,
        blank=True,
        null=True,
    )
