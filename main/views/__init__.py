__all__ = (
    "IndexView",
    "CollectionDetailView",
    "CollectionListView",
    "CollectionCreateView",
    "CollectionUpdateView",
    "CollectionDeleteView",
    "CollectionRelationCreateView",
    "CollectionRelationDeleteView",
    "ItemCreateView",
    "ItemDetailView",
    "ItemUpdateView",
    "ItemDeleteView",
    "ItemRelationCreateView",
    "ItemRelationDeleteView",
    "StatDefinitionCreateView",
    "StatDefinitionUpdateView",
    "StatDefinitionDeleteView",
    "UserLoginView",
    "UserLogoutView",
    "UserRegisterView",
    "UserProfileView",
    "UserPictureUploadView",
    "UserPictureDeleteView",
)

from django.views.generic import TemplateView

from ..models import Collection as CollectionModel
from ..models import User as UserModel
from .collection_relations import (
    CollectionRelationCreateView,
    CollectionRelationDeleteView,
)
from .collections import (
    CollectionCreateView,
    CollectionDeleteView,
    CollectionDetailView,
    CollectionListView,
    CollectionUpdateView,
)
from .item_relations import ItemRelationCreateView, ItemRelationDeleteView
from .items import ItemCreateView, ItemDeleteView, ItemDetailView, ItemUpdateView
from .stat_definitions import (
    StatDefinitionCreateView,
    StatDefinitionDeleteView,
    StatDefinitionUpdateView,
)
from .users import (
    UserLoginView,
    UserLogoutView,
    UserPictureDeleteView,
    UserPictureUploadView,
    UserProfileView,
    UserRegisterView,
)


class IndexView(TemplateView):
    template_name = "main/index.html"

    _NEW_USER_LIMIT = 6
    _NEW_COLLECTION_LIMIT = 6
    _RECENTLY_ACTIVE_COLLECTION_LIMIT = 6

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "new_users": self._get_new_users(),
                "new_collections": self._get_new_collections(),
                "recently_active_collections": self._get_recently_active_collections(),
            }
        )
        return context

    def _get_available_collections(self):
        user = self.request.user
        base_qs = CollectionModel.objects.all()
        if user.has_perm("main.view_collection"):
            return base_qs
        collections = base_qs.filter(
            visibility=CollectionModel.VisibilityChoices.PUBLIC
        )
        if user.is_authenticated:
            collections |= user.collections.all()
        return collections

    def _get_new_users(self):
        return UserModel.objects.order_by("-date_joined")[: self._NEW_USER_LIMIT]

    def _get_new_collections(self):
        return self._get_available_collections().order_by("-created_at")[
            : self._NEW_COLLECTION_LIMIT
        ]

    def _get_recently_active_collections(self):
        return self._get_available_collections().order_by("-items_updated_at")[
            : self._RECENTLY_ACTIVE_COLLECTION_LIMIT
        ]
