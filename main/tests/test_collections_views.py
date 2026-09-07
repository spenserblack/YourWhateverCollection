from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse_lazy
from model_bakery import baker

from ..models import Collection, User


class TestCollectionListView(TestCase):
    url = reverse_lazy("main:collection-list")

    def test_unauthenticated_visibility(self):
        """
        It shows a list of public collections.
        """

        public_collection = baker.make(
            Collection,
            name="Test Public Collection",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        private_collection = baker.make(
            Collection,
            name="Test Private Collection",
            visibility=Collection.VisibilityChoices.PRIVATE,
        )
        response = self.client.get(self.url)

        with self.subTest("Public collections are visible without authenticating"):
            self.assertContains(response, public_collection.name)

        with self.subTest("Private collections are hidden"):
            self.assertNotContains(response, private_collection.name)

    def test_authenticated_visibility(self):
        """
        It shows a list of public and owned collections.
        """

        user = baker.make(User)
        public_collection = baker.make(
            Collection,
            name="Test Public Collection",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        owned_private_collection = baker.make(
            Collection,
            name="My Private Collection",
            visibility=Collection.VisibilityChoices.PRIVATE,
            created_by=user,
        )
        other_private_collection = baker.make(
            Collection,
            name="Their Private Collection",
            visibility=Collection.VisibilityChoices.PRIVATE,
        )
        self.client.force_login(user)
        response = self.client.get(self.url)

        with self.subTest("Public collections are always visible"):
            self.assertContains(response, public_collection.name)

        with self.subTest("Private collections are visible to the owner"):
            self.assertContains(response, owned_private_collection.name)

        with self.subTest(
            "Private collections are hidden from authenticated users who are not owners"
        ):
            self.assertNotContains(response, other_private_collection.name)


class TestCollectionDetailView(TestCase):
    def test_heading(self):
        # NOTE: While this test is for headings, it also implicitly tests that URLs are
        #       working properly.
        top_level = baker.make(
            Collection,
            visibility=Collection.VisibilityChoices.PUBLIC,
            name="Top Level",
            slug="top-level",
        )
        nested = baker.make(
            Collection,
            parent_item__name="My Item",
            parent_item__slug="my-item",
            parent_item__collection=top_level,
            visibility=Collection.VisibilityChoices.PUBLIC,
            name="Nested",
            slug="nested",
        )

        tests = [
            (top_level, "<h2>Top Level</h2>"),
            (nested, "<h2>Top Level / My Item / Nested</h2>"),
        ]

        for collection, expected in tests:
            with self.subTest("Absolute URL", collection=collection):
                response = self.client.get(collection.get_absolute_url())
                self.assertContains(response, expected, 1)
            with self.subTest("Relative URL", collection=collection):
                response = self.client.get(collection.get_relative_url())
                self.assertContains(response, expected, 1)

    def test_private_collections(self):
        collection = baker.make(
            Collection, visibility=Collection.VisibilityChoices.PRIVATE
        )
        url = collection.get_absolute_url()

        with self.subTest("Anonymous users cannot see private collections"):
            response = self.client.get(url)
            # TODO: Prompt login instead?
            self.assertEqual(response.status_code, 404)

        random_user = baker.make(User)
        creator = collection.created_by
        viewer = baker.make(User)
        content_type = ContentType.objects.get_for_model(Collection)
        view_permission = Permission.objects.get(
            codename="view_collection", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)

        tests = [
            ("Unrelated users cannot see private collections", random_user, 404),
            ("Creators can see private collections", creator, 200),
            (
                "Users with the main.view_collection permission can view collections",
                viewer,
                200,
            ),
        ]

        for message, user, status_code in tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(url)
                self.assertEqual(response.status_code, status_code)


class TestCollectionCreateView(TestCase):
    url = reverse_lazy("main:collection-create")

    def test_unauthenticated(self):
        """
        It redirects to the login page.
        """
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_post(self):
        user = baker.make(settings.AUTH_USER_MODEL, username="testuser")
        self.client.force_login(user)
        data = {
            "name": "My Favorite Movies",
            "item_name": "movie",
            "item_name_plural": "movies",
            "visibility": Collection.VisibilityChoices.PRIVATE,
        }
        response = self.client.post(self.url, data)
        collection = Collection.objects.latest("created_at")

        with self.subTest("It redirects to the collection's page"):
            self.assertRedirects(response, collection.get_absolute_url())

        for field, value in data.items():
            with self.subTest("It saves the field's value", field=field):
                self.assertEqual(getattr(collection, field), value)
