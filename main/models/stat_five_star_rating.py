__all__ = "StatFiveStarRating"

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from .shared import (
    FIVE_STAR_RATING_DECIMAL_PLACES,
    FIVE_STAR_RATING_DIGITS,
    FIVE_STAR_RATING_MAX_VALUE,
    FIVE_STAR_RATING_MIN_VALUE,
)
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
        MinValueValidator(FIVE_STAR_RATING_MIN_VALUE),
        MaxValueValidator(FIVE_STAR_RATING_MAX_VALUE),
    ]

    value = models.DecimalField(
        _("value"),
        max_digits=FIVE_STAR_RATING_DIGITS,
        decimal_places=FIVE_STAR_RATING_DECIMAL_PLACES,
        validators=value_validators,
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = _("five star rating")
        verbose_name_plural = _("five star ratings")
