__all__ = ("UserRegisterForm", "UserProfilePictureForm")

from django import forms
from django.contrib.auth.forms import BaseUserCreationForm
from django.utils.translation import gettext_lazy as _
from PIL import Image

from ..models import User


class UserRegisterForm(BaseUserCreationForm):
    """
    A user creation form that registers a new user.
    """

    next = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta(BaseUserCreationForm.Meta):
        model = User
        fields = ("username", "display_name", "email", "birthday")

    def get_success_url(self) -> str | None:
        return self.cleaned_data.get("next")


# NOTE: See https://docs.djangoproject.com/en/dev/ref/forms/fields/#imagefield
class UserProfilePictureForm(forms.Form):
    """
    A form to upload a profile picture.
    """

    _RESIZED_CLEANED_DATA_FIELD = "resized"
    picture = forms.ImageField(
        required=True,
        help_text=_("An image that is at least %(width)sx%(height)s pixels")
        % {"width": User.PICTURE_WIDTH, "height": User.PICTURE_HEIGHT},
    )

    def clean_picture(self):
        picture = self.cleaned_data["picture"]
        User.check_image(picture.image)
        return picture

    def get_picture(self) -> Image.Image:
        return Image.open(self.cleaned_data["picture"])
