__all__ = ("item_relation_form_factory",)

from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext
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

            # TODO: Make this code prettier.
            if (
                (
                    not user.has_perm("main.add_itemrelation")
                    or user.has_perm("main.change_itemrelation")
                )
                and cleaned_data.get("create_reverse", False)
                and (related_item := cleaned_data.get("related_item")) is not None
                and not related_item.is_owned_by(user)
            ):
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
