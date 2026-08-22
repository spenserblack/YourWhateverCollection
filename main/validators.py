__all__ = ("UsernameValidator", "WordValidator", "ForbiddenUsernameValidator")

import re
from collections.abc import Iterable

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.deconstruct import deconstructible
from django.utils.translation import gettext_lazy as _


@deconstructible
class UsernameValidator(RegexValidator):
    regex = r"^[a-z][a-z0-9_-]*\Z"
    message = _(
        "Enter a valid username. This value must start with an unaccented letter a-z or A-Z, followed by any number letters a-z or A-Z, numbers 0-9, or special characters - and _."
    )
    flags = re.IGNORECASE | re.ASCII


@deconstructible
class WordValidator:
    """
    Validator that asserts that a word is not used.
    """

    words: set[str] = set()
    message = _("Do not use that word")
    code = "invalid"
    inverse_match = False

    def __init__(
        self,
        words: Iterable[str] | None = None,
        message=None,
        code: str | None = None,
        inverse_match: bool | None = None,
    ):
        if words is not None:
            self.words = set(words)
        if message is not None:
            self.message = message
        if self.code is not None:
            self.code = code
        if inverse_match is not None:
            self.inverse_match = inverse_match

    def __call__(self, value):
        """
        Asserts that the value is one of the words (or *not* one of the words if
        inverse_match is True).
        """
        contains = value in self.words
        is_invalid = contains if self.inverse_match else not contains
        if is_invalid:
            raise ValidationError(self.message, code=self.code, params={"value": value})

    def __eq__(self, other):
        return (
            isinstance(other, WordValidator)
            and self.words == other.words
            and self.message == other.message
            and self.code == other.code
            and self.inverse_match == other.inverse_match
        )


@deconstructible
class ForbiddenUsernameValidator(WordValidator):
    words = {
        "settings",
        "core",
        "static",
        "files",
        "-",
        "redirect",
        "media",
        "login",
        "log-in",
        "logout",
        "log-out",
        "register",
        "signup",
        "sign-up",
    }
    message = _("That username is reserved.")
    inverse_match = True
