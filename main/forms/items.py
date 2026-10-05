__all__ = ("ItemForm",)

from django import forms

from ..models import Item


class ItemForm(forms.ModelForm):
    """
    This is the main item form. This is not, however, always the *complete* item form,
    because of dynamic field definitions.
    """

    class Meta:
        model = Item
        fields = ("name", "visibility")
