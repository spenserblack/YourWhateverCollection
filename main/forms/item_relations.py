__all__ = ("item_relation_form_factory", "ItemRelationConfirmDelete")

from django import forms
from django.utils.translation import gettext_lazy as _

from ..models import Collection, Item, ItemRelation, User

_OWNED_ITEM_CHOICE_ERROR_MESSAGES = {
    "invalid_choice": _("Choose an item that you have access to.")
}


def _item_choice_factory(user: User, collection: Collection):
    # TODO: Same question about item and collection ownership seen in other TODOs.
    # NOTE: Right now, users with these permissions can see private items.
    if collection.is_owned_by(user) or user.has_perm("main.add_itemrelation"):
        queryset = collection.items.all()
    else:
        queryset = Item.objects.none()
    return forms.ModelChoiceField(
        queryset, error_messages=_OWNED_ITEM_CHOICE_ERROR_MESSAGES
    )


def item_relation_form_factory(
    user: User, left_collection: Collection, right_collection: Collection
):
    class ItemRelationForm(forms.ModelForm):
        left = _item_choice_factory(user, left_collection)
        right = _item_choice_factory(user, right_collection)

        class Meta:
            model = ItemRelation
            fields = ("left", "right", "label")

    return ItemRelationForm


class ItemRelationConfirmDelete(forms.Form):
    next = forms.CharField(required=False, widget=forms.HiddenInput)

    def redirect_url(self) -> str | None:
        return self.cleaned_data.get("next")
