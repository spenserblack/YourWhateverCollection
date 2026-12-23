from typing import override

from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from ..models import Collection, CollectionRelation, Item, ItemRelation, User


class TestCollectionRelationCreateView(TestCase):
    viewname = "main:collectionrelation-create"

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

    def test_editor(self):
        editor = User.objects.create_user("editor")
        content_type = ContentType.objects.get_for_model(CollectionRelation)
        add_permission = Permission.objects.get(
            codename="add_collectionrelation", content_type=content_type
        )
        editor.user_permissions.add(add_permission)
        self.client.force_login(editor)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_post(self):
        editor = User.objects.create_user("editor")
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
        related_collection = baker.make(Collection, name="Actors", slug="actors")
        self.client.force_login(editor)
        data = {
            "related_collection": related_collection.pk,
            "relationship_name": "Acted in",
            "reverse_relationship_name": "",
            "create_reverse": False,
        }
        response = self.client.post(self.url, data)

        collection_relation = CollectionRelation.objects.get()

        self.assertEqual(collection_relation.collection, self.collection)
        self.assertEqual(collection_relation.related_collection, related_collection)
        self.assertEqual(
            collection_relation.relationship_name, data["relationship_name"]
        )

        with self.subTest("It redirects to the left collection's homepage"):
            self.assertRedirects(
                response, collection_relation.collection.get_absolute_url()
            )

        with self.subTest("A reverse relation was not created"):
            self.assertFalse(
                CollectionRelation.objects.filter(
                    collection=related_collection, related_collection=self.collection
                ).exists()
            )

    def test_post_with_reverse_relation(self):
        adder = User.objects.create_user("adder")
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
        adder.user_permissions.add(
            view_collection_permission, add_collection_relation_permission
        )
        related_collection = baker.make(Collection, name="Actors", slug="actors")
        self.client.force_login(adder)
        data = {
            "related_collection": related_collection.pk,
            "relationship_name": "Acted in",
            "reverse_relationship_name": "",
            "create_reverse": True,
        }
        self.client.post(self.url, data)

        reverse_relations = CollectionRelation.objects.filter(
            collection=related_collection, related_collection=self.collection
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
        related_collection = baker.make(
            Collection,
            name="Actors",
            slug="actors",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        self.client.force_login(self.owner)
        data = {
            "related_collection": related_collection.pk,
            "relationship_name": "Acted in",
            "reverse_relationship_name": "",
            "create_reverse": True,
        }
        response = self.client.post(self.url, data)

        self.assertFalse(
            CollectionRelation.objects.filter(
                collection=related_collection, related_collection=self.collection
            ).exists()
        )

        self.assertContains(
            response,
            "You can only create a reverse relationship if you own the related collection.",
            count=1,
        )


class TestCollectionRelationDeleteView(TestCase):
    viewname = "main:collectionrelation-delete"

    @override
    def setUp(self):
        super().setUp()
        self.collection_relation = baker.make(
            CollectionRelation,
            collection__name="Movies",
            collection__slug="movies",
            collection__visibility=Collection.VisibilityChoices.PUBLIC,
            related_collection__name="Actors",
            related_collection__slug="actors",
            related_collection__visibility=Collection.VisibilityChoices.PUBLIC,
        )
        self.url = reverse(
            self.viewname,
            kwargs={
                "collection__pk": self.collection_relation.collection.pk,
                "collection__slug": self.collection_relation.collection.slug,
                "related_collection__pk": self.collection_relation.related_collection.pk,
                "related_collection__slug": self.collection_relation.related_collection.slug,
            },
        )
        self.deleter = User.objects.create_user("deleter")
        content_type = ContentType.objects.get_for_model(CollectionRelation)
        delete_permission = Permission.objects.get(
            codename="delete_collectionrelation",
            content_type=content_type,
        )
        self.deleter.user_permissions.add(delete_permission)

    def test_permissions(self):
        with self.subTest("Unauthenticated users are sent to the login page"):
            response = self.client.get(self.url)
            self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

        standard_user = User.objects.create_user("standard-user")
        collection_owner = User.objects.create_user("collection-owner")
        self.collection_relation.collection.owners.add(collection_owner)
        related_collection_owner = User.objects.create_user("related-collection-owner")
        self.collection_relation.related_collection.owners.add(related_collection_owner)

        tests = [
            ("Users without permission cannot access", standard_user, 403),
            ("Owners of the collection can access", collection_owner, 200),
            (
                "Owners of only the related collection cannot access",
                related_collection_owner,
                403,
            ),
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

    def test_without_item_relations(self):
        # NOTE: 1 reverse relationship.
        baker.make(
            CollectionRelation,
            collection=self.collection_relation.related_collection,
            related_collection=self.collection_relation.collection,
        )
        baker.make(
            ItemRelation,
            item__collection=self.collection_relation.related_collection,
            related_item__collection=self.collection_relation.collection,
        )

        self.client.force_login(self.deleter)

        response = self.client.get(self.url)
        self.assertNotContains(response, "This will remove")

    def test_with_item_relations(self):
        """
        It warns the user they will delete a certain number of item relationships.
        """
        item = baker.make(Item, collection=self.collection_relation.collection)

        # NOTE: 3 item relationships under the collection relationship.
        for _index in range(3):
            baker.make(
                ItemRelation,
                item__collection=self.collection_relation.collection,
                related_item__collection=self.collection_relation.related_collection,
            )

        # NOTE: 1 reverse relationship.
        baker.make(
            CollectionRelation,
            collection=self.collection_relation.related_collection,
            related_collection=self.collection_relation.collection,
        )
        baker.make(
            ItemRelation,
            item__collection=self.collection_relation.related_collection,
            related_item=item,
        )

        self.client.force_login(self.deleter)

        response = self.client.get(self.url)
        self.assertContains(
            response,
            '<p class="warning">This will remove three item relationships.</p>',
            html=True,
            count=1,
        )

    def test_post(self):
        """
        It deletes the relation.
        """
        self.client.force_login(self.deleter)

        response = self.client.post(self.url)
        self.assertFalse(
            CollectionRelation.objects.filter(pk=self.collection_relation.pk).exists()
        )

        with self.subTest("It redirects to main collection"):
            self.assertRedirects(
                response, self.collection_relation.collection.get_absolute_url()
            )

    def test_post_with_related_item(self):
        """
        It deletes any item relations that depended on the collection relationship.
        """
        item = baker.make(Item, collection=self.collection_relation.collection)
        related_item = baker.make(
            Item, collection=self.collection_relation.related_collection
        )
        item_relation = baker.make(ItemRelation, item=item, related_item=related_item)

        baker.make(
            CollectionRelation,
            collection=self.collection_relation.related_collection,
            related_collection=self.collection_relation.collection,
        )
        reverse_item_relation = baker.make(
            ItemRelation, item=related_item, related_item=item
        )

        self.client.force_login(self.deleter)

        self.client.post(self.url)
        self.assertFalse(
            CollectionRelation.objects.filter(pk=self.collection_relation.pk).exists()
        )

        with self.subTest("It should remove the dependent item relationship"):
            self.assertFalse(ItemRelation.objects.filter(pk=item_relation.pk).exists())

        with self.subTest("It should not affect reverse relationships"):
            self.assertTrue(
                ItemRelation.objects.filter(pk=reverse_item_relation.pk).exists()
            )
