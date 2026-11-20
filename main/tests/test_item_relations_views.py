from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse
from django.utils.html import format_html
from model_bakery import baker

from ..models import Collection, Item, ItemRelation, User


class TestItemRelationCreateView(TestCase):
    viewname = "main:itemrelation-create"

    def setUp(self):
        super().setUp()
        self.collection = baker.make(Collection, name="Movies", slug="movies")
        self.related_collection = baker.make(Collection, name="Actors", slug="actors")
        self.collection.related.add(self.related_collection)
        self.item = baker.make(
            Item, collection=self.collection, name="Dr. Acula", slug="dr-acula"
        )
        self.related_item = baker.make(
            Item, collection=self.related_collection, name="Vlad", slug="vlad"
        )

        self.url = reverse(
            self.viewname,
            kwargs={
                "collection__pk": self.collection.pk,
                "collection__slug": self.collection.slug,
                "item__pk": self.item.pk,
                "item__slug": self.item.slug,
                "related_collection__pk": self.related_collection.pk,
                "related_collection__slug": self.related_collection.slug,
            },
        )

    def test_unauthenticated(self):
        """
        It redirects to the login page.
        """
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_permissions(self):
        standard_user = baker.make(User, username="standard_user")
        left_owner = baker.make(User, username="left_owner")
        self.collection.owners.add(left_owner)
        right_owner = baker.make(User, username="right_owner")
        self.related_collection.owners.add(right_owner)
        both_owner = baker.make(User, username="both_owner")
        self.collection.owners.add(both_owner)
        self.related_collection.owners.add(both_owner)

        creator = baker.make(User, username="creator")
        content_type = ContentType.objects.get_for_model(ItemRelation)
        add_permission = Permission.objects.get(
            codename="add_itemrelation", content_type=content_type
        )
        creator.user_permissions.add(add_permission)

        tests = [
            (standard_user, 403),
            (left_owner, 403),
            (right_owner, 403),
            (both_owner, 200),
            (creator, 200),
        ]

        for user, status_code in tests:
            with self.subTest("Privileged users can create item relations", user=user):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertEqual(response.status_code, status_code)

    def test_post(self):
        creator = baker.make(User, username="creator")
        content_type = ContentType.objects.get_for_model(ItemRelation)
        add_permission = Permission.objects.get(
            codename="add_itemrelation", content_type=content_type
        )

        item_content_type = ContentType.objects.get_for_model(Item)
        item_view_permission = Permission.objects.get(
            codename="view_item", content_type=item_content_type
        )

        creator.user_permissions.add(add_permission, item_view_permission)
        self.client.force_login(creator)

        data = {
            "left": self.item.pk,
            "right": self.related_item.pk,
            "label": "Star",
        }

        response = self.client.post(self.url, data)

        item_relation = ItemRelation.objects.get()

        self.assertEqual(item_relation.left, self.item)
        self.assertEqual(item_relation.right, self.related_item)
        self.assertEqual(item_relation.label, data["label"])

        with self.subTest("It redirects to the left item's homepage"):
            self.assertRedirects(response, self.item.get_absolute_url())


class TestItemRelationDeleteView(TestCase):
    viewname = "main:itemrelation-delete"

    def setUp(self):
        super().setUp()
        self.item_relation = baker.make(
            ItemRelation,
            left__collection__name="Movies",
            left__collection__slug="movies",
            left__collection__visibility=Collection.VisibilityChoices.PUBLIC,
            left__name="Dr. Acula",
            left__slug="dr-acula",
            left__visibility=Item.VisibilityChoices.PUBLIC,
            right__collection__name="Actors",
            right__collection__slug="actors",
            right__collection__visibility=Collection.VisibilityChoices.PUBLIC,
            right__name="Vlad",
            right__slug="vlad",
            right__visibility=Item.VisibilityChoices.PUBLIC,
        )
        self.url = reverse(
            self.viewname,
            kwargs={
                "left__pk": self.item_relation.left.pk,
                "left__slug": self.item_relation.left.slug,
                "right__pk": self.item_relation.right.pk,
                "right__slug": self.item_relation.right.slug,
            },
        )
        self.deleter = baker.make(User, username="deleter")
        content_type = ContentType.objects.get_for_model(ItemRelation)
        delete_permission = Permission.objects.get(
            codename="delete_itemrelation",
            content_type=content_type,
        )
        self.deleter.user_permissions.add(delete_permission)

    def test_next_url(self):
        """
        If set in the GET param, next is a hidden input.
        """
        self.client.force_login(self.deleter)
        next_url = self.item_relation.left.get_absolute_url()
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
        right_owner = baker.make(User)
        both_owner = baker.make(User)
        self.item_relation.left.collection.owners.add(left_owner)
        self.item_relation.right.collection.owners.add(right_owner)
        self.item_relation.left.collection.owners.add(both_owner)
        self.item_relation.right.collection.owners.add(both_owner)

        tests = [
            ("Users without permission cannot access", standard_user, 403),
            ("Owners of only the left relation cannot access", left_owner, 403),
            ("Owners of the right relation cannot access", right_owner, 403),
            ("Owners of both the left and right relations can access", both_owner, 200),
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
        self.assertFalse(ItemRelation.objects.filter(pk=self.item_relation.pk).exists())

        with self.subTest("It redirects to the left item by default"):
            self.assertRedirects(response, reverse("main:index"))

    def test_post_with_next(self):
        """
        It redirects to the next URL.
        """
        next_url = self.item_relation.left.get_absolute_url()
        self.client.force_login(self.deleter)
        response = self.client.post(self.url, {"next": next_url})
        self.assertRedirects(response, next_url)
