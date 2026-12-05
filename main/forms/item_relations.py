__all__ = ("item_relation_form_factory",)

from django import forms
from django.utils.translation import gettext_lazy as _

from ..models import Item, ItemRelation, User

_OWNED_ITEM_CHOICE_ERROR_MESSAGES = {
    "invalid_choice": _("Choose an item that you have access to.")
}


def _item_choice_factory(user: User):
    if user.has_perm("main.add_itemrelation"):
        queryset = Item.objects.all()
    elif user.is_authenticated:
        queryset = user.items.all()
    else:
        queryset = Item.objects.none()
    queryset |= Item.objects.filter(visibility=Item.VisibilityChoices.PUBLIC)
    return forms.ModelChoiceField(
        queryset, error_messages=_OWNED_ITEM_CHOICE_ERROR_MESSAGES
    )


def item_relation_form_factory(user: User):
    class ItemRelationForm(forms.ModelForm):
        related_item = _item_choice_factory(user)

        class Meta:
            model = ItemRelation
            fields = ("related_item", "relationship_name", "reverse_relationship_name")

    return ItemRelationForm
