__all__ = ("StatDefinitionForm",)

from django import forms

from ..models import StatDefinition


class StatDefinitionForm(forms.ModelForm):
    class Meta:
        model = StatDefinition
        fields = ("label", "description", "help_text", "kind", "order")
