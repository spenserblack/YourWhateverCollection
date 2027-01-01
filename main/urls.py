from django.urls import path

from . import views

app_name = "main"

urlpatterns = (
    path("", views.IndexView.as_view(), name="index"),
    path(
        "collections/",
        views.CollectionListView.as_view(),
        name="collection-list",
    ),
    path(
        "collections/<int:pk>-<slug:slug>/",
        views.CollectionDetailView.as_view(),
        name="collection-detail",
    ),
    path(
        "collections/<int:parent_item__collection__pk>-<slug:parent_item__collection__slug>/<int:parent_item__pk>-<slug:parent_item__slug>/<int:pk>-<slug:slug>/",
        views.CollectionDetailView.as_view(),
        name="collection-detail",
    ),
    path(
        "collections/new/",
        views.CollectionCreateView.as_view(),
        name="collection-create",
    ),
    path(
        "collections/<int:pk>-<slug:slug>/edit/",
        views.CollectionUpdateView.as_view(),
        name="collection-update",
    ),
    path(
        "collections/<int:pk>-<slug:slug>/delete/",
        views.CollectionDeleteView.as_view(),
        name="collection-delete",
    ),
    path(
        "collections/<int:collection__pk>-<slug:collection__slug>/items/new/",
        views.ItemCreateView.as_view(),
        name="item-create",
    ),
    path(
        "collections/<int:collection__pk>-<slug:collection__slug>/items/<int:pk>-<slug:slug>/",
        views.ItemDetailView.as_view(),
        name="item-detail",
    ),
    path(
        "collections/<int:collection__pk>-<slug:collection__slug>/items/<int:pk>-<slug:slug>/edit/",
        views.ItemUpdateView.as_view(),
        name="item-update",
    ),
    path(
        "collections/<int:collection__pk>-<slug:collection__slug>/items/<int:pk>-<slug:slug>/delete/",
        views.ItemDeleteView.as_view(),
        name="item-delete",
    ),
    path(
        "collections/<int:collection__pk>-<slug:collection__slug>/new-relation/",
        views.CollectionRelationCreateView.as_view(),
        name="collectionrelation-create",
    ),
    path(
        "collections/<int:collection__pk>-<slug:collection__slug>/relation-to/<int:related_collection__pk>-<slug:related_collection__slug>/confirm-delete/",
        views.CollectionRelationDeleteView.as_view(),
        name="collectionrelation-delete",
    ),
    path(
        "collections/<int:collection__pk>-<slug:collection__slug>/items/<int:item__pk>-<slug:item__slug>/new-relation/<int:related_collection__pk>-<slug:related_collection__slug>/",
        views.ItemRelationCreateView.as_view(),
        name="itemrelation-create",
    ),
    path(
        "items/<int:item__pk>-<slug:item__slug>/relation-to/<int:related_item__pk>-<slug:related_item__slug>/confirm-delete/",
        views.ItemRelationDeleteView.as_view(),
        name="itemrelation-delete",
    ),
    path(
        "collections/<int:collection__pk>-<slug:collection__slug>/stat-definitions/new/",
        views.StatDefinitionCreateView.as_view(),
        name="statdefinition-create",
    ),
    path(
        "collections/<int:collection__pk>-<slug:collection__slug>/stat-definitions/<int:pk>/edit/",
        views.StatDefinitionUpdateView.as_view(),
        name="statdefinition-update",
    ),
    path(
        "collections/<int:collection__pk>-<slug:collection__slug>/stat-definitions/<int:pk>/confirm-delete/",
        views.StatDefinitionDeleteView.as_view(),
        name="statdefinition-delete",
    ),
    path("users/register/", views.UserRegisterView.as_view(), name="register"),
    path("users/login/", views.UserLoginView.as_view(), name="login"),
    path("users/logout/", views.UserLogoutView.as_view(), name="logout"),
    path("users/", views.UserProfileView.as_view(), name="profile"),
    path("users/<str:username>/", views.UserProfileView.as_view(), name="profile"),
    path(
        "users/<str:username>/upload-picture/",
        views.UserPictureUploadView.as_view(),
        name="profile-picture-upload",
    ),
    path(
        "users/<str:username>/delete-picture/",
        views.UserPictureDeleteView.as_view(),
        name="profile-picture-delete",
    ),
)
