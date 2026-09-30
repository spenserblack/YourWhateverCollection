from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse
from django.utils.html import format_html
from model_bakery import baker

from ..models import Collection, CollectionRelation, User


class TestCollectionRelationCreateView(TestCase):
    viewname = "main:collectionrelation-create"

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

    def test_form_initial(self):
        self.client.force_login(self.owner)
        response = self.client.get(self.url)
        needle = format_html(
            '<option value="{value}" selected>{label}</option>',
            value=self.collection.pk,
            label=str(self.collection),
        )
        self.assertContains(response, needle, count=1, html=True)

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

    def test_editor(self):
        editor = baker.make(User)
        content_type = ContentType.objects.get_for_model(CollectionRelation)
        add_permission = Permission.objects.get(
            codename="add_collectionrelation", content_type=content_type
        )
        editor.user_permissions.add(add_permission)
        self.client.force_login(editor)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_post(self):
        editor = baker.make(User, username="staff")
        collection_content_type = ContentType.objects.get_for_model(Collection)
        collection_relation_content_type = ContentType.objects.get_for_model(
            CollectionRelation
        )
        view_collection_permission = Permission.objects.get(
            codename="view_collection", content_type=collection_content_type
        )
        add_collection_relation_permission = Permission.objects.get(
            codename="add_collectionrelation",
            content_type=collection_relation_content_type,
        )
        editor.user_permissions.add(
            view_collection_permission, add_collection_relation_permission
        )
        actors = baker.make(Collection, name="Actors", slug="actors")
        self.client.force_login(editor)
        data = {
            "left": self.collection.pk,
            "right": actors.pk,
            "left_name": "Acted in",
            "right_name": "",
        }
        response = self.client.post(self.url, data)

        collection_relation = CollectionRelation.objects.get()

        self.assertEqual(collection_relation.left, self.collection)
        self.assertEqual(collection_relation.right, actors)
        self.assertEqual(collection_relation.left_name, data["left_name"])

        with self.subTest("It redirects to the left collection's homepage"):
            self.assertRedirects(response, collection_relation.left.get_absolute_url())


class TestCollectionRelationDeleteView(TestCase):
    viewname = "main:collectionrelation-delete"

    def setUp(self):
        super().setUp()
        self.collection_relation = baker.make(
            CollectionRelation,
            left__name="Movies",
            left__slug="movies",
            left__visibility=Collection.VisibilityChoices.PUBLIC,
            right__name="Actors",
            right__slug="actors",
            right__visibility=Collection.VisibilityChoices.PUBLIC,
        )
        self.url = reverse(
            self.viewname,
            kwargs={
                "left__pk": self.collection_relation.left.pk,
                "left__slug": self.collection_relation.left.slug,
                "right__pk": self.collection_relation.right.pk,
                "right__slug": self.collection_relation.right.slug,
            },
        )
        self.deleter = baker.make(User, username="deleter")
        content_type = ContentType.objects.get_for_model(CollectionRelation)
        delete_permission = Permission.objects.get(
            codename="delete_collectionrelation",
            content_type=content_type,
        )
        self.deleter.user_permissions.add(delete_permission)

    def test_next_url(self):
        """
        If set in the GET param, next is a hidden input.
        """
        self.client.force_login(self.deleter)
        next_url = self.collection_relation.left.get_absolute_url()
        needle = format_html(
            '<input type="hidden" name="next" value="{next}" id="id_next">',
            next=next_url,
        )
        response = self.client.get(self.url, {"next": next_url})
        self.assertContains(response, needle, count=1, html=True)

    def test_permissions(self):
        with self.subTest("Unauthenticated users are sent to the login page"):
            response = self.client.get(self.url)
            self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

        standard_user = baker.make(User)
        left_owner = baker.make(User)
        self.collection_relation.left.owners.add(left_owner)
        right_owner = baker.make(User)
        self.collection_relation.right.owners.add(right_owner)

        tests = [
            ("Users without permission cannot access", standard_user, 403),
            ("Owners of the left relation can access", left_owner, 200),
            ("Owners of the right relation can access", right_owner, 200),
            (
                "Users with the main.delete_collectionrelation permission can access",
                self.deleter,
                200,
            ),
        ]

        for message, user, expected_status_code in tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertEqual(response.status_code, expected_status_code)

    def test_post(self):
        """
        It deletes the relation.
        """
        self.client.force_login(self.deleter)

        response = self.client.post(self.url)
        self.assertFalse(
            CollectionRelation.objects.filter(pk=self.collection_relation.pk).exists()
        )

        with self.subTest("It redirects to the homepage"):
            self.assertRedirects(response, reverse("main:index"))

    def test_post_with_next(self):
        """
        It redirects to the next URL.
        """
        next_url = self.collection_relation.left.get_absolute_url()
        self.client.force_login(self.deleter)
        response = self.client.post(self.url, {"next": next_url})
        self.assertRedirects(response, next_url)
