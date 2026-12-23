from typing import override

from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse
from django.utils.html import format_html
from model_bakery import baker

from ..models import Collection, StatDefinition, User


class TestStatDefinitionCreateView(TestCase):
    viewname = "main:statdefinition-create"

    @override
    def setUp(self):
        super().setUp()
        self.collection = baker.make(Collection, name="Movies", slug="movies")
        self.owner = User.objects.create_user("owner")
        self.collection.owners.add(self.owner)
        self.url = reverse(
            self.viewname,
            kwargs={
                "collection__pk": self.collection.pk,
                "collection__slug": self.collection.slug,
            },
        )

    def test_unauthenticated(self):
        """
        It redirects to the login page.
        """
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_owner_permissions(self):
        self.client.force_login(self.owner)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

        needles = [
            "<h3>New stat definition</h3>",
            '<button type="submit" class="primary">Create</button>',
        ]
        for needle in needles:
            with self.subTest("The page is conditionally rendered for creation"):
                self.assertContains(response, needle, count=1, html=True)

    def test_creator(self):
        creator = User.objects.create_user("creator")
        content_type = ContentType.objects.get_for_model(StatDefinition)
        add_permission = Permission.objects.get(
            codename="add_statdefinition", content_type=content_type
        )
        creator.user_permissions.add(add_permission)
        self.client.force_login(creator)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_post(self):
        creator = User.objects.create_user("staff")
        collection_content_type = ContentType.objects.get_for_model(Collection)
        stat_definition_content_type = ContentType.objects.get_for_model(StatDefinition)
        view_collection_permission = Permission.objects.get(
            codename="view_collection", content_type=collection_content_type
        )
        add_stat_definition_permission = Permission.objects.get(
            codename="add_statdefinition",
            content_type=stat_definition_content_type,
        )
        creator.user_permissions.add(
            view_collection_permission, add_stat_definition_permission
        )
        self.client.force_login(creator)
        data = {
            "label": "Synopsis",
            "description": "A plot synopsis of the movie.",
            "help_text": "Avoid writing a review. Just describe the overall plot.",
            "kind": StatDefinition.KindChoices.LARGE_TEXT,
            "order": 1,
        }
        response = self.client.post(self.url, data)

        stat_definition = StatDefinition.objects.get()

        self.assertEqual(stat_definition.collection, self.collection)

        for field, value in data.items():
            with self.subTest("It sets the value", field=field):
                self.assertEqual(getattr(stat_definition, field), value)

        with self.subTest("It redirects to the collection's homepage"):
            self.assertRedirects(response, self.collection.get_absolute_url())


class TestStatDefinitionUpdateView(TestCase):
    viewname = "main:statdefinition-update"

    @override
    def setUp(self):
        super().setUp()
        self.stat_definition = baker.make(
            StatDefinition,
            label="Rating",
            collection__name="Movies",
            collection__slug="movies",
        )
        self.owner = User.objects.create_user("owner")
        self.stat_definition.collection.owners.add(self.owner)
        self.url = reverse(
            self.viewname,
            kwargs={
                "collection__pk": self.stat_definition.collection.pk,
                "collection__slug": self.stat_definition.collection.slug,
                "pk": self.stat_definition.pk,
            },
        )

    def test_unauthenticated(self):
        """
        It redirects to the login page.
        """
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_owner_permissions(self):
        self.client.force_login(self.owner)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

        needles = [
            format_html("<h3>Update {}</h3>", str(self.stat_definition)),
            '<button type="submit" class="primary">Update</button>',
        ]
        for needle in needles:
            with self.subTest("The page is conditionally rendered for updating"):
                self.assertContains(response, needle, count=1, html=True)

    def test_editor(self):
        editor = User.objects.create_user("editor")
        content_type = ContentType.objects.get_for_model(StatDefinition)
        edit_permission = Permission.objects.get(
            codename="change_statdefinition", content_type=content_type
        )
        editor.user_permissions.add(edit_permission)
        self.client.force_login(editor)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_post(self):
        editor = User.objects.create_user("staff")
        collection_content_type = ContentType.objects.get_for_model(Collection)
        stat_definition_content_type = ContentType.objects.get_for_model(StatDefinition)
        view_collection_permission = Permission.objects.get(
            codename="view_collection", content_type=collection_content_type
        )
        edit_stat_definition_permission = Permission.objects.get(
            codename="change_statdefinition",
            content_type=stat_definition_content_type,
        )
        editor.user_permissions.add(
            view_collection_permission, edit_stat_definition_permission
        )
        self.client.force_login(editor)
        data = {
            "label": "Synopsis",
            "description": "A plot synopsis of the movie.",
            "help_text": "Avoid writing a review. Just describe the overall plot.",
            "kind": StatDefinition.KindChoices.LARGE_TEXT,
            "order": 1,
        }
        response = self.client.post(self.url, data)

        self.stat_definition.refresh_from_db()

        for field, value in data.items():
            with self.subTest("It sets the value", field=field):
                self.assertEqual(getattr(self.stat_definition, field), value)

        with self.subTest("It redirects to the collection's homepage"):
            self.assertRedirects(
                response, self.stat_definition.collection.get_absolute_url()
            )


class TestStatDefinitionDeleteView(TestCase):
    viewname = "main:statdefinition-delete"

    @override
    def setUp(self):
        super().setUp()
        self.stat_definition = baker.make(
            StatDefinition,
            label="Rating",
            collection__name="Movies",
            collection__slug="movies",
        )
        self.owner = User.objects.create_user("owner")
        self.stat_definition.collection.owners.add(self.owner)
        self.url = reverse(
            self.viewname,
            kwargs={
                "collection__pk": self.stat_definition.collection.pk,
                "collection__slug": self.stat_definition.collection.slug,
                "pk": self.stat_definition.pk,
            },
        )

    def test_unauthenticated(self):
        """
        It redirects to the login page.
        """
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_owner_permissions(self):
        self.client.force_login(self.owner)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_deleter(self):
        deleter = User.objects.create_user("deleter")
        content_type = ContentType.objects.get_for_model(StatDefinition)
        delete_permission = Permission.objects.get(
            codename="delete_statdefinition", content_type=content_type
        )
        deleter.user_permissions.add(delete_permission)
        self.client.force_login(deleter)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_post(self):
        collection = self.stat_definition.collection
        deleter = User.objects.create_user("staff")
        collection_content_type = ContentType.objects.get_for_model(Collection)
        stat_definition_content_type = ContentType.objects.get_for_model(StatDefinition)
        view_collection_permission = Permission.objects.get(
            codename="view_collection", content_type=collection_content_type
        )
        delete_stat_definition_permission = Permission.objects.get(
            codename="delete_statdefinition",
            content_type=stat_definition_content_type,
        )
        deleter.user_permissions.add(
            view_collection_permission, delete_stat_definition_permission
        )
        self.client.force_login(deleter)
        response = self.client.post(self.url)

        with self.subTest("It deletes the stat definition"):
            self.assertFalse(collection.stat_definitions.exists())

        with self.subTest("It redirects to the collection's homepage"):
            self.assertRedirects(response, collection.get_absolute_url())
