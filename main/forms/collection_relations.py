__all__ = ("collection_relation_form_factory",)

from typing import Any

from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from ..models import Collection, CollectionRelation, User

_OWNED_COLLECTION_CHOICE_ERROR_MESSAGES = {
    "invalid_choice": _("Choose a collection that you own.")
}


def _collection_choice_factory(user: User):
    if user.has_perm("main.add_collectionrelation") or user.has_perm(
        "main.change_collectionrelation"
    ):
        queryset = Collection.objects.all()
    elif user.is_authenticated:
        queryset = user.collections.all()
    else:
        queryset = Collection.objects.none()
    queryset |= Collection.objects.filter(
        visibility=Collection.VisibilityChoices.PUBLIC
    )
    return forms.ModelChoiceField(
        queryset, error_messages=_OWNED_COLLECTION_CHOICE_ERROR_MESSAGES
    )


def _create_reverse_disallowed(user: User, cleaned_data: dict[str, Any]):
    """
    Returns ``True`` if the user is attempting to create a reverse relationship *and*
    they don't have permission to.
    """
    # NOTE: With these permissions we assume they can do anything, and just leave the
    #       rest up to form validation.
    if user.has_perm("main.add_collectionrelation") or user.has_perm(
        "main.change_collectionrelation"
    ):
        return False
    if not cleaned_data.get("create_reverse", False):
        return False
    related_collection: Collection | None = cleaned_data.get("related_collection")
    return not (related_collection is None or related_collection.is_owned_by(user))


def collection_relation_form_factory(user: User):
    class CollectionRelationForm(forms.ModelForm):
        related_collection = _collection_choice_factory(user)

        create_reverse = forms.BooleanField(
            required=False,
            label=_("Create reverse relationship?"),
            help_text=_(
                "This will also create a relationship from the selected collection to this collection."
            ),
        )

        class Meta:
            model = CollectionRelation
            fields = (
                "related_collection",
                "relationship_name",
                "reverse_relationship_name",
            )

        def clean(self):
            cleaned_data = super().clean()

            if _create_reverse_disallowed(user, cleaned_data):
                self.add_error(
                    "create_reverse",
                    ValidationError(
                        gettext(
                            "You can only create a reverse relationship if you own the related collection."
                        ),
                        code="permission",
                    ),
                )

            return cleaned_data

        def should_save_reverse(self) -> bool:
            return self.cleaned_data.get("create_reverse", False)

        def save_reverse(self, commit=True):
            """
            Saves the reverse relationship.

            This *must* be called *after* ``save()``.
            """
            instance: CollectionRelation = self.instance
            reverse_relation = CollectionRelation(
                collection=instance.related_collection,
                related_collection=instance.collection,
                relationship_name=instance.reverse_relationship_name,
                reverse_relationship_name=instance.relationship_name,
            )
            if commit:
                reverse_relation.save()
            return reverse_relation

    return CollectionRelationForm
