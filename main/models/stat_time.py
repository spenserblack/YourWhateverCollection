__all__ = "StatTime"
from django.db import models
from django.utils.translation import gettext_lazy as _

from .stat import Stat


class StatTime(Stat):
    base = models.OneToOneField(
        Stat,
        on_delete=models.CASCADE,
        verbose_name=_("base"),
        primary_key=True,
        parent_link=True,
        related_name="time",
    )
    value = models.TimeField(_("value"), blank=True, null=True)

    class Meta:
        verbose_name = _("time stat")
        verbose_name_plural = _("time stats")
