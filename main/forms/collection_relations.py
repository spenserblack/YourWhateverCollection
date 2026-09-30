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
    return forms.ModelChoiceField(
        queryset, error_messages=_OWNED_COLLECTION_CHOICE_ERROR_MESSAGES
    )


def collection_relation_form_factory(user: User):
    class CollectionRelationForm(forms.ModelForm):
        left = _collection_choice_factory(user)
        right = _collection_choice_factory(user)

        class Meta:
            model = CollectionRelation
            fields = ("left", "right", "left_name", "right_name")

    return CollectionRelationForm


class CollectionRelationConfirmDelete(forms.Form):
    next = forms.CharField(required=False, widget=forms.HiddenInput)

    def redirect_url(self) -> str | None:
        return self.cleaned_data.get("next")
