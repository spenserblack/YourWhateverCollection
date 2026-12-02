__all__ = ("collection_relation_form_factory",)

from django import forms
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


def collection_relation_form_factory(user: User):
    class CollectionRelationForm(forms.ModelForm):
        related_collection = _collection_choice_factory(user)

        class Meta:
            model = CollectionRelation
            fields = (
                "related_collection",
                "relationship_name",
                "reverse_relationship_name",
            )

    return CollectionRelationForm
