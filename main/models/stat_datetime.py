__all__ = "StatDateTime"
from django.db import models
from django.utils.translation import gettext_lazy as _

from .stat import Stat


class StatDateTime(Stat):
    base = models.OneToOneField(
        Stat,
        on_delete=models.CASCADE,
        verbose_name=_("base"),
        primary_key=True,
        parent_link=True,
        related_name="datetime",
    )
    value = models.DateTimeField(_("value"), blank=True, null=True)

    class Meta:
        verbose_name = _("datetime stat")
        verbose_name_plural = _("datetime stats")
