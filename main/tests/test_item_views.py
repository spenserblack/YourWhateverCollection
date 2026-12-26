import unittest.mock
from datetime import datetime
from decimal import Decimal
from typing import override

from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html
from model_bakery import baker

from ..models import (
    Collection,
    CollectionRelation,
    Item,
    ItemRelation,
    StatDefinition,
    StatFiveStarRating,
    StatSmallText,
    User,
)


class TestItemCreateView(TestCase):
    @override
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.collection = baker.make(
            Collection,
            name="Movies",
            slug="movies",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )

    @override
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.url = reverse(
            "main:item-create",
            kwargs={
                "collection__pk": cls.collection.pk,
                "collection__slug": cls.collection.slug,
            },
        )

    def test_unauthenticated(self):
        """
        It redirects to the login page.
        """
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_permissions(self):
        standard_user = User.objects.create_user("standard-user")
        owner = User.objects.create_user("owner")
        self.collection.owners.add(owner)
        creator = User.objects.create_user("creator")
        content_type = ContentType.objects.get_for_model(Item)
        add_permission = Permission.objects.get(
            codename="add_item", content_type=content_type
        )
        creator.user_permissions.add(add_permission)

        tests = [
            ("Standard user", standard_user, 403),
            ("Owner", owner, 200),
            ("Staff with add permission", creator, 200),
        ]

        for message, user, status_code in tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertEqual(response.status_code, status_code)

    @unittest.mock.patch("django.utils.timezone.now")
    def test_post(self, mock_timezone_now):
        now = datetime(2005, 12, 2, tzinfo=timezone.UTC)
        mock_timezone_now.return_value = now
        """
        It creates an item if the main form and all stat forms are valid.
        """
        description = baker.make(
            StatDefinition,
            collection=self.collection,
            kind=StatDefinition.KindChoices.SMALL_TEXT,
            label="Description",
        )
        rating = baker.make(
            StatDefinition,
            collection=self.collection,
            kind=StatDefinition.KindChoices.FIVE_STAR_RATING,
            label="Rating",
        )

        creator = User.objects.create_user("creator")
        content_type = ContentType.objects.get_for_model(Item)
        add_permission = Permission.objects.get(
            codename="add_item", content_type=content_type
        )
        creator.user_permissions.add(add_permission)
        self.client.force_login(creator)

        DESCRIPTION = "A movie about a vampire"
        RATING = Decimal("4.5")

        data = {
            "main-name": "Dr. Acula",
            "main-visibility": Item.VisibilityChoices.PUBLIC,
            f"{description.pk}-value": DESCRIPTION,
            f"{rating.pk}-value": RATING,
        }

        response = self.client.post(self.url, data)

        item = Item.objects.get()

        with self.subTest("The item's collection is set"):
            self.assertEqual(item.collection, self.collection)

        with self.subTest("The item's slug is set"):
            self.assertEqual(item.slug, "dr-acula")

        with self.subTest("The creator is set as an owner"):
            self.assertIn(creator, item.owners.all())

        with self.subTest("A stat for the description was created"):
            self.assertTrue(
                StatSmallText.objects.filter(
                    definition=description, item=item, value=DESCRIPTION
                ).exists()
            )

        with self.subTest("A stat for the rating was created"):
            self.assertTrue(
                StatFiveStarRating.objects.filter(
                    definition=rating, item=item, value=RATING
                ).exists()
            )

        with self.subTest("It redirects to the item's detail view"):
            self.assertRedirects(response, item.get_absolute_url())

        with self.subTest("It sets the collection's `items_updated_at` field"):
            self.assertEqual(item.collection.items_updated_at, now)


class TestItemDetailView(TestCase):
    @override
    def setUp(self):
        super().setUp()
        self.item = baker.make(
            Item,
            collection__name="Movies",
            collection__slug="movies",
            collection__visibility=Item.VisibilityChoices.PUBLIC,
            name="Dr. Acula",
            slug="dr-acula",
        )
        self.url = self.item.get_absolute_url()

    def test_permissions(self):
        standard_user = User.objects.create_user("standard-user")
        owner = User.objects.create_user("owner")
        self.item.collection.owners.add(owner)
        self.item.owners.add(owner)
        viewer = User.objects.create_user("viewer")
        content_type = ContentType.objects.get_for_model(Item)
        view_permission = Permission.objects.get(
            codename="view_item", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)

        tests = [
            (
                "All users can view public items",
                standard_user,
                Item.VisibilityChoices.PUBLIC,
                200,
            ),
            (
                "Not all users can view private items",
                standard_user,
                Item.VisibilityChoices.PRIVATE,
                404,
            ),
            (
                "Owners can view private items",
                owner,
                Item.VisibilityChoices.PRIVATE,
                200,
            ),
            (
                "Viewers can view private items",
                viewer,
                Item.VisibilityChoices.PRIVATE,
                200,
            ),
        ]

        for message, user, visibility, status_code in tests:
            with self.subTest(message, visibility=visibility):
                self.client.force_login(user)
                self.item.visibility = visibility
                self.item.save()
                response = self.client.get(self.url)
                self.assertEqual(response.status_code, status_code)

        with self.subTest("Unauthenticated users can view public items"):
            self.item.visibility = Item.VisibilityChoices.PUBLIC
            self.item.save()
            self.client.logout()
            response = self.client.get(self.url)
            self.assertEqual(response.status_code, 200)

    def test_edit_link(self):
        self.item.visibility = Item.VisibilityChoices.PUBLIC
        self.item.save()
        standard_user = User.objects.create_user("standard-user")
        owner = User.objects.create_user("owner")
        self.item.collection.owners.add(owner)
        viewer = User.objects.create_user("viewer")
        content_type = ContentType.objects.get_for_model(Item)
        view_permission = Permission.objects.get(
            codename="view_item", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)
        editor = User.objects.create_user("editor")
        change_permission = Permission.objects.get(
            codename="change_item", content_type=content_type
        )
        editor.user_permissions.add(change_permission)
        negative_tests = [standard_user, viewer]
        positive_tests = [owner, editor]
        NEEDLE = format_html(
            '<a href="{url}" class="button primary">Edit</a>',
            url=reverse(
                "main:item-update",
                kwargs={
                    "collection__pk": self.item.collection.pk,
                    "collection__slug": self.item.collection.slug,
                    "pk": self.item.pk,
                    "slug": self.item.slug,
                },
            ),
        )

        for user in negative_tests:
            with self.subTest(
                "The button is not shown to users without permission", user=user
            ):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertNotContains(response, NEEDLE, html=True)

        for user in positive_tests:
            with self.subTest(
                "The button is shown to users with permission", user=user
            ):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertContains(response, NEEDLE, html=True, count=1)

    def test_delete_link(self):
        self.item.visibility = Item.VisibilityChoices.PUBLIC
        self.item.save()
        standard_user = User.objects.create_user("standard-user")
        owner = User.objects.create_user("owner")
        self.item.collection.owners.add(owner)
        viewer = User.objects.create_user("viewer")
        content_type = ContentType.objects.get_for_model(Item)
        view_permission = Permission.objects.get(
            codename="view_item", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)
        deleter = User.objects.create_user("deleter")
        delete_permission = Permission.objects.get(
            codename="delete_item", content_type=content_type
        )
        deleter.user_permissions.add(delete_permission)
        negative_tests = [standard_user, viewer]
        positive_tests = [owner, deleter]
        NEEDLE = format_html(
            '<a href="{url}" class="button danger">Delete</a>',
            url=reverse(
                "main:item-delete",
                kwargs={
                    "collection__pk": self.item.collection.pk,
                    "collection__slug": self.item.collection.slug,
                    "pk": self.item.pk,
                    "slug": self.item.slug,
                },
            ),
        )

        for user in negative_tests:
            with self.subTest(
                "The button is not shown to users without permission", user=user
            ):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertNotContains(response, NEEDLE, html=True)

        for user in positive_tests:
            with self.subTest(
                "The button is shown to users with permission", user=user
            ):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertContains(response, NEEDLE, html=True, count=1)

    def test_stat_visibility(self):
        viewer = User.objects.create_user("viewer")
        content_type = ContentType.objects.get_for_model(Item)
        view_permission = Permission.objects.get(
            codename="view_item", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)
        self.client.force_login(viewer)

        stat_description = baker.make(
            StatSmallText,
            item=self.item,
            definition__collection=self.item.collection,
            definition__kind=StatDefinition.KindChoices.SMALL_TEXT,
            defintion__label="Description",
            value="This is a description of Dr. Acula.",
        )
        stat_review = baker.make(
            StatSmallText,
            item=self.item,
            definition__collection=self.item.collection,
            definition__kind=StatDefinition.KindChoices.SMALL_TEXT,
            defintion__label="Review",
            value="It's good!",
        )
        new_definition = baker.make(
            StatDefinition,
            collection=self.item.collection,
            kind=StatDefinition.KindChoices.SMALL_TEXT,
            label="New definition",
        )

        # NOTE: We delete the review's definition to prove that deleted definitions do not show up on the item's details.
        stat_review.definition.delete()

        STAT_FORMAT = "<dt>{label}</dt><dd>{value}</dd>"

        description_needle = format_html(
            STAT_FORMAT,
            label=stat_description.definition.label,
            value=stat_description.value,
        )
        review_needle = format_html(
            STAT_FORMAT, label=stat_review.definition.label, value=stat_review.value
        )
        new_definition_needle = format_html(
            STAT_FORMAT, label=new_definition.label, value="---"
        )

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

        with self.subTest("The description stat is displayed"):
            self.assertContains(response, description_needle, count=1, html=True)

        with self.subTest("The review stat with a deleted definition is not displayed"):
            self.assertNotContains(response, review_needle, html=True)

        with self.subTest("The new definition is displayed without a value"):
            self.assertContains(response, new_definition_needle, count=1, html=True)

    def test_related_items(self):
        viewer = User.objects.create_user("viewer")
        content_type = ContentType.objects.get_for_model(Item)
        view_permission = Permission.objects.get(
            codename="view_item", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)
        self.client.force_login(viewer)

        related_collection = baker.make(
            Collection,
            name="Actors",
            slug="actors",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        baker.make(
            CollectionRelation,
            collection=self.item.collection,
            related_collection=related_collection,
        )
        public_related_item = baker.make(
            Item,
            collection=related_collection,
            name="Public item",
            slug="public-item",
            visibility=Item.VisibilityChoices.PUBLIC,
        )
        private_owned_related_item = baker.make(
            Item,
            collection=related_collection,
            name="Private owned item",
            slug="private-owned-item",
            visibility=Item.VisibilityChoices.PRIVATE,
        )
        private_owned_related_item.owners.add(viewer)
        private_unowned_related_item = baker.make(
            Item,
            collection=related_collection,
            name="Private unowned item",
            slug="private-unowned-item",
            visibility=Item.VisibilityChoices.PRIVATE,
        )

        related_items = (
            public_related_item,
            private_owned_related_item,
            private_unowned_related_item,
        )
        for related_item in related_items:
            baker.make(ItemRelation, item=self.item, related_item=related_item)

        response = self.client.get(self.url)

        with self.subTest("The user can see a public related item"):
            self.assertContains(response, public_related_item.name, count=1)

        with self.subTest("The user can see a private related item that they own"):
            self.assertContains(response, private_owned_related_item.name, count=1)

        with self.subTest(
            "The user cannot see a private related item that they do not own"
        ):
            self.assertNotContains(response, private_unowned_related_item.name)

    def test_no_related_items_from_related_collection(self):
        related_collection = baker.make(
            Collection,
            name="Actors",
            slug="actors",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        baker.make(
            CollectionRelation,
            collection=self.item.collection,
            related_collection=related_collection,
        )

        viewer = User.objects.create_user("viewer")
        content_type = ContentType.objects.get_for_model(Item)
        view_permission = Permission.objects.get(
            codename="view_item", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)
        self.client.force_login(viewer)

        response = self.client.get(self.url)

        self.assertContains(
            response,
            "<p>There are currently no related items from this collection.</p>",
            html=True,
            count=1,
        )

    def test_add_relation_permissions(self):
        related_collection = baker.make(
            Collection,
            name="Actors",
            slug="actors",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        baker.make(
            CollectionRelation,
            collection=self.item.collection,
            related_collection=related_collection,
        )

        NEEDLE = format_html(
            '<a href="{url}" class="button primary">Add relation</a>',
            url=reverse(
                "main:itemrelation-create",
                kwargs={
                    "collection__pk": self.item.collection.pk,
                    "collection__slug": self.item.collection.slug,
                    "item__pk": self.item.pk,
                    "item__slug": self.item.slug,
                    "related_collection__pk": related_collection.pk,
                    "related_collection__slug": related_collection.slug,
                },
            ),
        )

        viewer = User.objects.create_user("viewer")
        content_type = ContentType.objects.get_for_model(Item)
        view_permission = Permission.objects.get(
            codename="view_item", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)

        owner = User.objects.create_user("owner")
        self.item.collection.owners.add(owner)
        self.item.owners.add(owner)

        with self.subTest(
            "The user should not see the add relation button", user=viewer
        ):
            self.client.force_login(viewer)
            response = self.client.get(self.url)
            self.assertNotContains(response, NEEDLE, html=True)

        with self.subTest("The user should see the add relation button", user=owner):
            self.client.force_login(owner)
            response = self.client.get(self.url)
            self.assertContains(response, NEEDLE, html=True, count=1)

    def test_delete_relation_permissions(self):
        related_collection = baker.make(
            Collection,
            name="Actors",
            slug="actors",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        baker.make(
            CollectionRelation,
            collection=self.item.collection,
            related_collection=related_collection,
        )
        related_item = baker.make(
            Item,
            collection=related_collection,
            name="Vlad",
            slug="vlad",
            visibility=Item.VisibilityChoices.PUBLIC,
        )
        baker.make(ItemRelation, item=self.item, related_item=related_item)

        viewer = User.objects.create_user("viewer")
        content_type = ContentType.objects.get_for_model(Item)
        view_permission = Permission.objects.get(
            codename="view_item", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)

        owner = User.objects.create_user("owner")
        self.item.collection.owners.add(owner)
        self.item.owners.add(owner)

        VIEW_NEEDLE = format_html(
            '<li><a href="{url}">{item}</a></li>',
            item=str(related_item),
            url=related_item.get_absolute_url(),
        )
        DELETE_NEEDLE = format_html(
            '<a class="button danger" href="{url}">Remove relation</a>',
            url=reverse(
                "main:itemrelation-delete",
                kwargs={
                    "item__pk": self.item.pk,
                    "item__slug": self.item.slug,
                    "related_item__pk": related_item.pk,
                    "related_item__slug": related_item.slug,
                },
            ),
        )

        positive_tests = [
            (
                "Viewers should see the simplified related item list",
                viewer,
                VIEW_NEEDLE,
            ),
            ("Owners should see the delete option", owner, DELETE_NEEDLE),
        ]

        negative_tests = [
            ("Viewers should not see the delete option", viewer, DELETE_NEEDLE),
            (
                "Owners should not see the simplified related item list",
                owner,
                VIEW_NEEDLE,
            ),
        ]

        for message, user, needle in positive_tests:
            with self.subTest(message, user=user):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertContains(response, needle, html=True, count=1)

        for message, user, needle in negative_tests:
            with self.subTest(message, user=user):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertNotContains(response, needle, html=True)


class TestItemUpdateView(TestCase):
    @override
    def setUp(self):
        super().setUp()
        self.item = baker.make(
            Item,
            collection__name="Movies",
            collection__slug="movies",
            collection__visibility=Collection.VisibilityChoices.PUBLIC,
            name="Dr. Acula",
            slug="dr-acula",
            visibility=Item.VisibilityChoices.PUBLIC,
        )
        self.url = reverse(
            "main:item-update",
            kwargs={
                "collection__pk": self.item.collection.pk,
                "collection__slug": self.item.collection.slug,
                "pk": self.item.pk,
                "slug": self.item.slug,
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
        owner = User.objects.create_user("owner")
        self.item.collection.owners.add(owner)
        editor = User.objects.create_user("editor")
        content_type = ContentType.objects.get_for_model(Item)
        change_permission = Permission.objects.get(
            codename="change_item", content_type=content_type
        )
        editor.user_permissions.add(change_permission)

        tests = [
            ("Standard user", standard_user, 403),
            ("Owner", owner, 200),
            ("Staff with change permission", editor, 200),
        ]

        for message, user, status_code in tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertEqual(response.status_code, status_code)

    @unittest.mock.patch("django.utils.timezone.now")
    def test_post(self, mock_timezone_now):
        now = datetime(2005, 12, 2, tzinfo=timezone.UTC)
        mock_timezone_now.return_value = now
        """
        It creates an item if the main form and all stat forms are valid.
        """
        # NOTE: An existing instance.
        description = baker.make(
            StatSmallText,
            definition__collection=self.item.collection,
            definition__kind=StatDefinition.KindChoices.SMALL_TEXT,
            definition__label="Description",
            item=self.item,
        )

        # NOTE: A new stat definition.
        rating = baker.make(
            StatDefinition,
            collection=self.item.collection,
            kind=StatDefinition.KindChoices.FIVE_STAR_RATING,
            label="Rating",
        )

        editor = User.objects.create_user("editor")
        content_type = ContentType.objects.get_for_model(Item)
        change_permission = Permission.objects.get(
            codename="change_item", content_type=content_type
        )
        editor.user_permissions.add(change_permission)
        self.client.force_login(editor)

        DESCRIPTION = "A movie about a vampire"
        RATING = Decimal("4.5")

        data = {
            "main-name": "Dr. Acula",
            "main-visibility": Item.VisibilityChoices.PUBLIC,
            f"{description.definition.pk}-value": DESCRIPTION,
            f"{rating.pk}-value": RATING,
        }

        response = self.client.post(self.url, data)

        item = Item.objects.get()
        description.refresh_from_db()

        with self.subTest("A stat for the description was updated"):
            self.assertEqual(description.value, DESCRIPTION)

        with self.subTest("A stat for the rating was created"):
            self.assertTrue(
                StatFiveStarRating.objects.filter(
                    definition=rating, item=item, value=RATING
                ).exists()
            )

        with self.subTest("It redirects to the item's detail view"):
            self.assertRedirects(response, item.get_absolute_url())

        with self.subTest("It sets the collection's `items_updated_at` field"):
            self.item.collection.refresh_from_db()
            self.assertEqual(self.item.collection.items_updated_at, now)


class TestItemDeleteView(TestCase):
    @override
    def setUp(self):
        super().setUp()
        self.item = baker.make(
            Item,
            collection__name="Movies",
            collection__slug="movies",
            collection__visibility=Collection.VisibilityChoices.PUBLIC,
            name="Dr. Acula",
            slug="dr-acula",
            visibility=Item.VisibilityChoices.PUBLIC,
        )
        self.url = reverse(
            "main:item-delete",
            kwargs={
                "collection__pk": self.item.collection.pk,
                "collection__slug": self.item.collection.slug,
                "pk": self.item.pk,
                "slug": self.item.slug,
            },
        )

    def test_unauthenticated(self):
        """
        It redirects to the login page.
        """
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_permissions(self):
        standard_user = User.objects.create_user("standard-user")
        owner = User.objects.create_user("owner")
        self.item.collection.owners.add(owner)
        deleter = User.objects.create_user("deleter")
        content_type = ContentType.objects.get_for_model(Item)
        delete_permission = Permission.objects.get(
            codename="delete_item", content_type=content_type
        )
        deleter.user_permissions.add(delete_permission)

        tests = [
            ("Standard user", standard_user, 403),
            ("Owner", owner, 200),
            ("Staff with delete permission", deleter, 200),
        ]

        for message, user, status_code in tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertEqual(response.status_code, status_code)

    @unittest.mock.patch("django.utils.timezone.now")
    def test_post(self, mock_timezone_now):
        now = datetime(2005, 12, 2, tzinfo=timezone.UTC)
        mock_timezone_now.return_value = now
        deleter = User.objects.create_user("deleter")
        content_type = ContentType.objects.get_for_model(Item)
        delete_permission = Permission.objects.get(
            codename="delete_item", content_type=content_type
        )
        deleter.user_permissions.add(delete_permission)
        self.client.force_login(deleter)

        response = self.client.post(self.url)

        with self.subTest("It deletes the item"):
            self.assertFalse(Item.objects.filter(pk=self.item.pk).exists())

        with self.subTest("It redirects to the collection's detail view"):
            self.assertRedirects(response, self.item.collection.get_absolute_url())

        with self.subTest("It sets the collection's `items_updated_at` field"):
            self.item.collection.refresh_from_db()
            self.assertEqual(self.item.collection.items_updated_at, now)
