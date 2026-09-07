__all__ = ("CollectionForm",)

from django import forms

from ..models import Collection


class CollectionForm(forms.ModelForm):
    class Meta:
        model = Collection
        fields = ("name", "item_name", "item_name_plural", "visibility")
