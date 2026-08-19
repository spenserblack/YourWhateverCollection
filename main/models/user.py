from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from ..validators import ForbiddenUsernameValidator, UsernameValidator


class User(AbstractUser):
    username_validator = UsernameValidator()
    forbidden_username_validator = ForbiddenUsernameValidator()
    username = models.CharField(
        _("username"),
        max_length=75,
        unique=True,
        help_text=_("Required. 75 characters or fewer. Letters, digits and -/_ only."),
        validators=[username_validator, forbidden_username_validator],
        error_messages={
            "unique": _("A user with that username already exists."),
        },
    )

    # NOTE: We replace the default first/last with a single unified name.
    first_name = None
    last_name = None
    display_name = models.CharField(_("display name"), blank=True, max_length=128)

    PICTURE_WIDTH = 500
    PICTURE_HEIGHT = 500
    IDENTICON_PIXEL_SIZE = 50
    picture = models.ImageField(_("picture"), blank=True)

    birthday = models.DateField(_("birthday"), blank=True, null=True)

    def get_age(self):
        if self.birthday is None:
            return None
        now = timezone.now()
        return now.date() - self.birthday

    # NOTE: Unrequire the email field.
    REQUIRED_FIELDS = []

    def clean(self):
        super().clean()
        self.name = self.name.strip()
