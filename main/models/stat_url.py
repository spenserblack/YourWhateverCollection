__all__ = "StatUrl"
from django.db import models
from django.utils.translation import gettext_lazy as _

from .stat import Stat


class StatUrl(Stat):
    base = models.OneToOneField(
        Stat,
        on_delete=models.CASCADE,
        verbose_name=_("base"),
        primary_key=True,
        parent_link=True,
        related_name="url",
    )
    value = models.URLField(_("value"), blank=True)

    class Meta:
        verbose_name = _("URL stat")
        verbose_name_plural = _("URL stats")
