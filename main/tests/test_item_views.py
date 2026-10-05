from decimal import Decimal

from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from ..models import (
    Collection,
    Item,
    StatDefinition,
    StatFiveStarRating,
    StatSmallText,
    User,
)


class TestItemCreateView(TestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.collection = baker.make(Collection, name="Movies", slug="movies")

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
        standard_user = baker.make(User)
        owner = baker.make(User)
        self.collection.owners.add(owner)
        creator = baker.make(User)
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

    def test_post(self):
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

        creator = baker.make(User)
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
