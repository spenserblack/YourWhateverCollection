__all__ = "StatSmallText"
from django.db import models
from django.utils.translation import gettext_lazy as _

from .stat import Stat


class StatSmallText(Stat):
    base = models.OneToOneField(
        Stat,
        on_delete=models.CASCADE,
        verbose_name=_("base"),
        primary_key=True,
        parent_link=True,
        related_name="small_text",
    )
    value = models.CharField(_("value"), max_length=255, blank=True)
