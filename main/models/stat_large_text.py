__all__ = "StatLargeText"
from django.db import models
from django.utils.translation import gettext_lazy as _

from .stat import Stat


class StatLargeText(Stat):
    base = models.OneToOneField(
        Stat,
        on_delete=models.CASCADE,
        verbose_name=_("base"),
        primary_key=True,
        parent_link=True,
        related_name="large_text",
    )
    value = models.TextField(_("value"), blank=True)

    class Meta:
        verbose_name = _("large text stat")
        verbose_name_plural = _("large text stats")
