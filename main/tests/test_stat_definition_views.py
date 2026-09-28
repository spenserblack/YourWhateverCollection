from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from ..models import Collection, StatDefinition, User


class TestStatDefinitionCreateView(TestCase):
    viewname = "main:statdefinition-create"

    def setUp(self):
        super().setUp()
        self.collection = baker.make(Collection, name="Movies", slug="movies")
        self.owner = baker.make(User)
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

    def test_creator(self):
        creator = baker.make(User)
        content_type = ContentType.objects.get_for_model(StatDefinition)
        add_permission = Permission.objects.get(
            codename="add_statdefinition", content_type=content_type
        )
        creator.user_permissions.add(add_permission)
        self.client.force_login(creator)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_post(self):
        creator = baker.make(User, username="staff")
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
