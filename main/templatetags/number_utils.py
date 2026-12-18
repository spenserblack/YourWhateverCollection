"""
Provides template tags to help with numbers.
"""

from typing import Any

from django import template
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

register = template.Library()

_NUMBER_TEXT: dict[Any, str] = {
    -9: _("negative nine"),
    -8: _("negative eight"),
    -7: _("negative seven"),
    -6: _("negative six"),
    -5: _("negative five"),
    -4: _("negative four"),
    -3: _("negative three"),
    -2: _("negative two"),
    -1: _("negative one"),
    0: _("zero"),
    1: pgettext_lazy("number name", "one"),
    2: _("two"),
    3: _("three"),
    4: _("four"),
    5: _("five"),
    6: _("six"),
    7: _("seven"),
    8: _("eight"),
    9: _("nine"),
}


@register.filter
def number_text(value):
    """
    Converts a single-digit integer into a word. All other arguments are converted to
    their string representation.
    """
    # NOTE: Using this instead of as a default argument to make stringification lazy.
    return _NUMBER_TEXT.get(value) or str(value)
