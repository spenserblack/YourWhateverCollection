__all__ = ("UserRegisterForm",)

from django import forms
from django.contrib.auth.forms import BaseUserCreationForm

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
