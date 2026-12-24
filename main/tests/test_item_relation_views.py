from typing import override

from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse
from django.utils.html import format_html
from model_bakery import baker

from ..models import Collection, CollectionRelation, Item, ItemRelation, User


class TestItemRelationCreateView(TestCase):
    viewname = "main:itemrelation-create"

    @override
    def setUp(self):
        super().setUp()
        self.collection = baker.make(Collection, name="Movies", slug="movies")
        self.related_collection = baker.make(Collection, name="Actors", slug="actors")
        self.collection.related.add(self.related_collection)
        self.item = baker.make(
            Item,
            collection=self.collection,
            name="Dr. Acula",
            slug="dr-acula",
            visibility=Item.VisibilityChoices.PUBLIC,
        )
        self.related_item = baker.make(
            Item,
            collection=self.related_collection,
            name="Vlad",
            slug="vlad",
            visibility=Item.VisibilityChoices.PUBLIC,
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
        standard_user = User.objects.create_user("standard-owner")
        item_owner = User.objects.create_user("item-owner")
        self.item.collection.owners.add(item_owner)
        self.item.owners.add(item_owner)
        related_item_owner = User.objects.create_user("related-item-owner")
        self.related_item.collection.owners.add(related_item_owner)
        self.related_item.owners.add(related_item_owner)
        both_owner = User.objects.create_user("both-owner")
        self.item.owners.add(both_owner)
        self.related_item.owners.add(both_owner)
        self.item.collection.owners.add(both_owner)
        self.related_item.collection.owners.add(both_owner)

        creator = User.objects.create_user("creator")
        content_type = ContentType.objects.get_for_model(ItemRelation)
        add_permission = Permission.objects.get(
            codename="add_itemrelation", content_type=content_type
        )
        creator.user_permissions.add(add_permission)

        tests = [
            (standard_user, 403),
            (item_owner, 200),
            (related_item_owner, 403),
            (both_owner, 200),
            (creator, 200),
        ]

        for user, status_code in tests:
            with self.subTest("Privileged users can create item relations", user=user):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertEqual(response.status_code, status_code)

    def test_related_item_options(self):
        OPTION_FORMAT = '<option value="{value}">{label}</option>'

        item_owner = User.objects.create_user("item-owner")
        self.item.collection.owners.add(item_owner)
        self.item.owners.add(item_owner)

        from_unrelated_collection = baker.make(
            Item,
            collection__visibility=Collection.VisibilityChoices.PUBLIC,
            name="Unrelated",
            slug="unrelated",
            visibility=Item.VisibilityChoices.PUBLIC,
        )
        from_other_related_collection = baker.make(
            Item,
            collection__visibility=Collection.VisibilityChoices.PUBLIC,
            name="Not Selected",
            slug="not-selected",
            visibility=Item.VisibilityChoices.PUBLIC,
        )
        baker.make(
            CollectionRelation,
            collection=self.item.collection,
            related_collection=from_other_related_collection.collection,
        )

        positive_tests = [self.related_item]
        negative_tests = [from_unrelated_collection, from_other_related_collection]

        self.client.force_login(item_owner)
        response = self.client.get(self.url)

        for item in positive_tests:
            with self.subTest("The option should be available", item=item):
                needle = format_html(OPTION_FORMAT, value=item.pk, label=str(item))
                self.assertContains(response, needle, html=True, count=1)

        for item in negative_tests:
            with self.subTest("The option should not be available", item=item):
                needle = format_html(OPTION_FORMAT, value=item.pk, label=str(item))
                self.assertNotContains(response, needle, html=True)

    def test_post(self):
        creator = User.objects.create_user("creator")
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
            "related_item": self.related_item.pk,
            "relationship_name": "Starring",
            "reverse_relationship_name": "Starred in",
        }

        response = self.client.post(self.url, data)

        item_relation = ItemRelation.objects.get()

        self.assertEqual(item_relation.item, self.item)
        self.assertEqual(item_relation.related_item, self.related_item)
        self.assertEqual(item_relation.relationship_name, data["relationship_name"])
        self.assertEqual(
            item_relation.reverse_relationship_name, data["reverse_relationship_name"]
        )

        with self.subTest("It redirects to the left item's homepage"):
            self.assertRedirects(response, self.item.get_absolute_url())

    def test_post_with_reverse_relation(self):
        owner = User.objects.create_user("owner")
        self.item.collection.owners.add(owner)
        self.item.owners.add(owner)
        self.related_item.collection.owners.add(owner)
        self.related_item.owners.add(owner)

        self.client.force_login(owner)

        data = {
            "related_item": self.related_item.pk,
            "relationship_name": "Starring",
            "reverse_relationship_name": "Starred in",
            "create_reverse": True,
        }
        self.client.post(self.url, data)

        reverse_relations = ItemRelation.objects.filter(
            item=self.related_item, related_item=self.item
        )
        self.assertEqual(len(reverse_relations), 1)

        reverse_relation = reverse_relations.get()
        self.assertEqual(
            reverse_relation.relationship_name, data["reverse_relationship_name"]
        )
        self.assertEqual(
            reverse_relation.reverse_relationship_name, data["relationship_name"]
        )

    def test_post_with_reverse_relation_but_no_permission(self):
        owner = User.objects.create_user("owner")
        self.item.collection.owners.add(owner)
        self.item.owners.add(owner)

        self.client.force_login(owner)

        data = {
            "related_item": self.related_item.pk,
            "relationship_name": "Starring",
            "reverse_relationship_name": "Starred in",
            "create_reverse": True,
        }
        response = self.client.post(self.url, data)

        self.assertFalse(
            ItemRelation.objects.filter(
                item=self.related_item, related_item=self.item
            ).exists()
        )

        self.assertContains(
            response,
            "You can only create a reverse relationship if you own the related item.",
            count=1,
        )


class TestItemRelationDeleteView(TestCase):
    viewname = "main:itemrelation-delete"

    @override
    def setUp(self):
        super().setUp()
        self.item_relation = baker.make(
            ItemRelation,
            item__collection__name="Movies",
            item__collection__slug="movies",
            item__collection__visibility=Collection.VisibilityChoices.PUBLIC,
            item__name="Dr. Acula",
            item__slug="dr-acula",
            item__visibility=Item.VisibilityChoices.PUBLIC,
            related_item__collection__name="Actors",
            related_item__collection__slug="actors",
            related_item__collection__visibility=Collection.VisibilityChoices.PUBLIC,
            related_item__name="Vlad",
            related_item__slug="vlad",
            related_item__visibility=Item.VisibilityChoices.PUBLIC,
        )
        self.url = reverse(
            self.viewname,
            kwargs={
                "item__pk": self.item_relation.item.pk,
                "item__slug": self.item_relation.item.slug,
                "related_item__pk": self.item_relation.related_item.pk,
                "related_item__slug": self.item_relation.related_item.slug,
            },
        )
        self.deleter = User.objects.create_user("deleter")
        item_content_type = ContentType.objects.get_for_model(Item)
        item_view_permission = Permission.objects.get(
            codename="view_item",
            content_type=item_content_type,
        )
        content_type = ContentType.objects.get_for_model(ItemRelation)
        delete_permission = Permission.objects.get(
            codename="delete_itemrelation",
            content_type=content_type,
        )
        self.deleter.user_permissions.add(item_view_permission, delete_permission)

    def test_permissions(self):
        with self.subTest("Unauthenticated users are sent to the login page"):
            response = self.client.get(self.url)
            self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

        standard_user = User.objects.create_user("standard-user")
        item_owner = User.objects.create_user("item-owner")
        related_item_owner = User.objects.create_user("related-item-owner")
        both_owner = User.objects.create_user("both-owner")
        self.item_relation.item.collection.owners.add(item_owner)
        self.item_relation.item.owners.add(item_owner)
        self.item_relation.related_item.collection.owners.add(related_item_owner)
        self.item_relation.related_item.owners.add(related_item_owner)
        self.item_relation.item.collection.owners.add(both_owner)
        self.item_relation.related_item.collection.owners.add(both_owner)
        self.item_relation.item.owners.add(both_owner)
        self.item_relation.related_item.owners.add(both_owner)

        tests = [
            ("Users without permission cannot access", standard_user, 403),
            ("Owners of the item cannot access", item_owner, 200),
            ("Owners of the related item cannot access", related_item_owner, 403),
            ("Owners of both items can access", both_owner, 200),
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

        with self.subTest("It redirects to the item by default"):
            self.assertRedirects(response, self.item_relation.item.get_absolute_url())
