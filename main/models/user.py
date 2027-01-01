__all__ = (
    "User",
    "picture_upload_to",
    "picture_thumbnail_upload_to",
    "identicon_upload_to",
    "identicon_thumbnail_upload_to",
)

from io import BytesIO
from typing import override

from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import UserManager as BaseUserManager
from django.core.files import File
from django.core.validators import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _
from PIL import Image

from ..utils.identicon import identicon
from ..validators import ForbiddenUsernameValidator, UsernameValidator


class UserManager(BaseUserManager):
    @override
    def create_user(self, *args, **kwargs):
        user = super().create_user(*args, **kwargs)
        user.set_identicon()
        return user

    @override
    def create_superuser(self, *args, **kwargs):
        user = super().create_superuser(*args, **kwargs)
        user.set_identicon()
        return user

    @override
    async def acreate_user(self, *args, **kwargs):
        user = await super().acreate_user(*args, **kwargs)
        user.set_identicon()
        return user

    @override
    async def acreate_superuser(self, *args, **kwargs):
        user = await super().acreate_superuser(*args, **kwargs)
        user.set_identicon()
        return user


def picture_upload_to(instance: "User", filename: str):
    return f"users/{instance.username}/picture/{filename}"


def picture_thumbnail_upload_to(instance: "User", filename: str):
    return f"users/{instance.username}/picture-thumbnail/{filename}"


def identicon_upload_to(instance: "User", filename: str):
    return f"users/{instance.username}/identicon/{filename}"


def identicon_thumbnail_upload_to(instance: "User", filename: str):
    return f"users/{instance.username}/identicon-thumbnail/{filename}"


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
    PICTURE_FORMAT = "PNG"
    IDENTICON_PIXEL_SIZE = 50
    picture = models.ImageField(
        _("picture"), blank=True, null=True, upload_to=picture_upload_to
    )
    identicon = models.ImageField(
        _("identicon"), editable=False, upload_to=identicon_upload_to
    )

    THUMBNAIL_WIDTH = 100
    THUMBNAIL_HEIGHT = 100

    picture_thumbnail = models.ImageField(
        _("picture thumbnail"),
        editable=False,
        null=True,
        upload_to=picture_thumbnail_upload_to,
    )
    identicon_thumbnail = models.ImageField(
        _("identicon thumbnail"),
        editable=False,
        upload_to=identicon_thumbnail_upload_to,
    )

    birthday = models.DateField(_("birthday"), blank=True, null=True)

    def get_age(self):
        if self.birthday is None:
            return None
        now = timezone.now()
        return now.date() - self.birthday

    def get_picture(self):
        """
        Gets the user's picture, defaulting to the identicon.
        """
        return self.picture or self.identicon

    def get_thumbnail(self):
        """
        Gets the user's picture thumbnail, defaulting to the identicon's thumbnail.
        """
        return self.picture_thumbnail or self.identicon_thumbnail

    @classmethod
    def _make_thumbnail(cls, image: Image.Image):
        thumbnail = image.copy()
        thumbnail.thumbnail((cls.THUMBNAIL_WIDTH, cls.THUMBNAIL_HEIGHT))
        return thumbnail

    def create_identicon(self):
        """
        Creates an identicon image and its thumbnail.

        ``username`` should be set before calling this.
        """
        if not self.username:
            raise ValueError("username must be set")
        image = identicon(
            self.PICTURE_WIDTH,
            self.PICTURE_HEIGHT,
            self.IDENTICON_PIXEL_SIZE,
            self.username,
        )
        thumbnail = self._make_thumbnail(image)

        return (image, thumbnail)

    def set_identicon(self):
        """
        Creates and saves the identicon for the user.
        """
        identicon, thumbnail = self.create_identicon()
        identicon_file = BytesIO()
        thumbnail_file = BytesIO()
        identicon.save(identicon_file, self.PICTURE_FORMAT)
        thumbnail.save(thumbnail_file, self.PICTURE_FORMAT)
        identicon_wrapper = File(identicon_file)
        thumbnail_wrapper = File(thumbnail_file)
        self.identicon.save(f"identicon.{self.PICTURE_FORMAT}", identicon_wrapper)
        self.identicon_thumbnail.save(
            f"thumbnail.{self.PICTURE_FORMAT}", thumbnail_wrapper
        )

    @classmethod
    def check_image(cls, image: Image.Image):
        """
        Checks if an image is large enough to be saved. Raises a ``ValidationError`` if
        not.
        """
        if image.width < cls.PICTURE_WIDTH or image.height < cls.PICTURE_HEIGHT:
            raise ValidationError(
                gettext(
                    "Profile picture's size must be at least %(width)sx%(height)s pixels"
                )
                % {"width": cls.PICTURE_WIDTH, "height": cls.PICTURE_HEIGHT},
                code="invalid",
            )

    @classmethod
    def clean_picture(cls, picture: Image.Image):
        """
        Asserts the minimum size of an image, and returns a copy resized and cropped to
        the required bounds.
        """
        cls.check_image(picture)
        width_padding = (picture.width - cls.PICTURE_WIDTH) / 2.0
        height_padding = (picture.height - cls.PICTURE_HEIGHT) / 2.0
        box = (
            width_padding,
            height_padding,
            picture.width - width_padding,
            picture.height - height_padding,
        )
        return picture.resize((cls.PICTURE_WIDTH, cls.PICTURE_HEIGHT), box=box)

    def set_picture(self, source: Image.Image):
        """
        Sets the picture and thumbnail for this user from the source image.
        """
        picture = self.clean_picture(source)
        thumbnail = self._make_thumbnail(picture)
        picture_file = BytesIO()
        thumbnail_file = BytesIO()
        picture.save(picture_file, self.PICTURE_FORMAT)
        thumbnail.save(thumbnail_file, self.PICTURE_FORMAT)
        picture_wrapper = File(picture_file)
        thumbnail_wrapper = File(thumbnail_file)
        self.picture.save(f"picture.{self.PICTURE_FORMAT}", picture_wrapper)
        self.picture_thumbnail.save(
            f"thumbnail.{self.PICTURE_FORMAT}", thumbnail_wrapper
        )

    # NOTE: Unrequire the email field.
    REQUIRED_FIELDS = []

    objects = UserManager()

    def clean(self):
        super().clean()
        self.display_name = self.display_name.strip()
        if not self.identicon:
            self.set_identicon()

    def get_absolute_url(self):
        return reverse("main:profile", kwargs={"username": self.username})

    def __str__(self):
        return self.display_name or self.get_username()

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")
