__all__ = ("CollectionForm", "CollectionBrowseForm")

from django import forms

from ..models import Collection


class CollectionForm(forms.ModelForm):
    class Meta:
        model = Collection
        fields = ("name", "item_name", "item_name_plural", "visibility")


class CollectionBrowseForm(forms.Form):
    order_by = forms.ChoiceField(
        choices=Collection.ORDERABLE_FIELDS, initial=Collection.DEFAULT_ORDER_FIELD
    )
    descending = forms.BooleanField(help_text="Reverse the order?", required=False)

    def get_queryset(self, queryset=None):
        order_by: str = self.cleaned_data["order_by"]
        descending: bool = self.cleaned_data.get("descending", False)
        if descending:
            order_by = "-" + order_by
        if queryset is None:
            queryset = Collection.objects.all()
        return queryset.order_by(order_by)
