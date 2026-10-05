__all__ = (
    "BaseVisibilityChoices",
    "SMALL_TEXT_SIZE",
    "FIVE_STAR_RATING_DIGITS",
    "FIVE_STAR_RATING_DECIMAL_PLACES",
    "FIVE_STAR_RATING_MIN_VALUE",
    "FIVE_STAR_RATING_MAX_VALUE",
)

from decimal import Decimal

from django.db import models
from django.utils.translation import gettext_lazy as _


class BaseVisibilityChoices(models.TextChoices):
    PRIVATE = "private", _("private")
    PUBLIC = "public", _("public")


SMALL_TEXT_SIZE = 255
FIVE_STAR_RATING_DIGITS = 2
FIVE_STAR_RATING_DECIMAL_PLACES = 1
FIVE_STAR_RATING_MIN_VALUE = Decimal("0.0")
FIVE_STAR_RATING_MAX_VALUE = Decimal("5.0")
