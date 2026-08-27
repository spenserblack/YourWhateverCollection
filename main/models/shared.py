__all__ = ("BaseVisibilityChoices",)

from django.db import models
from django.utils.translation import gettext_lazy as _


class BaseVisibilityChoices(models.TextChoices):
    PRIVATE = "private", _("private")
    PUBLIC = "public", _("public")
