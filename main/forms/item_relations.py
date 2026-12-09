__all__ = ("item_relation_form_factory",)

from typing import Any

from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from ..models import Collection, Item, ItemRelation, User

_OWNED_ITEM_CHOICE_ERROR_MESSAGES = {
    "invalid_choice": _("Choose an item that you have access to.")
}


def _item_choice_factory(user: User, related_collection: Collection):
    potential_related_items = related_collection.items.all()
    if user.has_perm("main.add_itemrelation"):
        queryset = potential_related_items
    elif user.is_authenticated:
        queryset = potential_related_items & user.items.all()
    else:
        queryset = Item.objects.none()
    queryset |= potential_related_items.filter(visibility=Item.VisibilityChoices.PUBLIC)
    return forms.ModelChoiceField(
        queryset, error_messages=_OWNED_ITEM_CHOICE_ERROR_MESSAGES
    )


def _create_reverse_disallowed(user: User, cleaned_data: dict[str, Any]):
    """
    Returns ``True`` if the user is attempting to create a reverse relationship *and*
    they don't have permission to.
    """
    # NOTE: With these permissions we assume they can do anything, and just leave the
    #       rest up to form validation.
    if user.has_perm("main.add_itemrelation") or user.has_perm(
        "main.change_itemrelation"
    ):
        return False
    if not cleaned_data.get("create_reverse", False):
        return False
    related_item: Item | None = cleaned_data.get("related_item")
    return not (related_item is None or related_item.is_owned_by(user))


def item_relation_form_factory(user: User, related_collection: Collection):
    class ItemRelationForm(forms.ModelForm):
        related_item = _item_choice_factory(user, related_collection)

        create_reverse = forms.BooleanField(
            required=False,
            label=_("Create reverse relationship?"),
            help_text=_(
                "This will also create a relationship from the selected item to this item."
            ),
        )

        class Meta:
            model = ItemRelation
            fields = ("related_item", "relationship_name", "reverse_relationship_name")

        def clean(self):
            cleaned_data = super().clean()

            if _create_reverse_disallowed(user, cleaned_data):
                self.add_error(
                    "create_reverse",
                    ValidationError(
                        gettext(
                            "You can only create a reverse relationship if you own the related item."
                        ),
                        code="permission",
                    ),
                )

            return cleaned_data

        def should_save_reverse(self) -> bool:
            return self.cleaned_data.get("create_reverse", False)

        def save_reverse(self, commit=True):
            instance: ItemRelation = self.instance
            reverse_relation = ItemRelation(
                item=instance.related_item,
                related_item=instance.item,
                relationship_name=instance.reverse_relationship_name,
                reverse_relationship_name=instance.relationship_name,
            )
            if commit:
                reverse_relation.save()
            return reverse_relation

    return ItemRelationForm
