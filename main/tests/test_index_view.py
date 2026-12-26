import unittest.mock
from datetime import datetime

from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.html import format_html, format_html_join
from model_bakery import baker

from ..models import Collection, User


class TestBase(TestCase):
    """
    These test cases aren't really for the index view, but for ``base.html``. But the
    the index view should be good enough for testing content repeated on all pages.
    """

    _LOGIN_CANARY = "Login"
    _LOGOUT_CANARY = "Logout"
    _REGISTER_CANARY = "Register"
    url = reverse_lazy("main:index")

    def test_user_is_anonymous(self):
        """
        A login button should be visible.
        """
        response = self.client.get(self.url)

        with self.subTest("The login button is visible"):
            self.assertContains(response, self._LOGIN_CANARY)

        with self.subTest("The register button is visible"):
            self.assertContains(response, self._REGISTER_CANARY)

        with self.subTest("The logout button is not visible"):
            self.assertNotContains(response, self._LOGOUT_CANARY)

    def test_user_is_authenticated(self):
        """
        A logout button should be visible.
        """
        user = User.objects.create_user("user")
        self.client.force_login(user)
        response = self.client.get(self.url)

        with self.subTest("The logout button is visible"):
            self.assertContains(response, self._LOGOUT_CANARY)

        with self.subTest("The login button is not visible"):
            self.assertNotContains(response, self._LOGIN_CANARY)

        with self.subTest("The register button is not visible"):
            self.assertNotContains(response, self._REGISTER_CANARY)


class TestIndexView(TestCase):
    url = reverse_lazy("main:index")

    def test_empty_database(self):
        response = self.client.get(self.url)

        with self.subTest("It shows a message for no users"):
            self.assertContains(
                response,
                "There are no registered users in this application yet.",
                count=1,
            )

        with self.subTest("It shows a message for no collections"):
            self.assertContains(
                response, "There are no collections in this application yet.", count=2
            )

    def test_recent_users(self):
        first_user = User.objects.create_user(
            "first-user", date_joined=datetime(2020, 1, 1, tzinfo=timezone.UTC)
        )
        second_user = User.objects.create_user(
            "second-user", date_joined=datetime(2021, 1, 1, tzinfo=timezone.UTC)
        )
        third_user = User.objects.create_user(
            "third-user", date_joined=datetime(2021, 2, 1, tzinfo=timezone.UTC)
        )
        recent_users = [third_user, second_user, first_user]

        CANARY = format_html_join(
            "",
            '<li><a href="{}">{}</a></li>',
            ((user.get_absolute_url(), str(user)) for user in recent_users),
        )

        response = self.client.get(self.url)
        self.assertContains(response, CANARY, html=True, count=1)

    def test_recent_collections_order(self):
        with unittest.mock.patch("django.utils.timezone.now") as mock_timezone_now:
            mock_timezone_now.return_value = datetime(2020, 1, 1, tzinfo=timezone.UTC)
            first_collection = baker.make(
                Collection,
                name="First",
                slug="first",
                visibility=Collection.VisibilityChoices.PUBLIC,
            )

        with unittest.mock.patch("django.utils.timezone.now") as mock_timezone_now:
            mock_timezone_now.return_value = datetime(2021, 1, 1, tzinfo=timezone.UTC)
            second_collection = baker.make(
                Collection,
                name="Second",
                slug="second",
                visibility=Collection.VisibilityChoices.PUBLIC,
            )

        with unittest.mock.patch("django.utils.timezone.now") as mock_timezone_now:
            mock_timezone_now.return_value = datetime(2021, 2, 1, tzinfo=timezone.UTC)
            third_collection = baker.make(
                Collection,
                name="Third",
                slug="third",
                visibility=Collection.VisibilityChoices.PUBLIC,
            )

        recent_collections = [third_collection, second_collection, first_collection]

        list_canary = format_html_join(
            "",
            '<li><a href="{}">{}</a></li>',
            (
                (collection.get_absolute_url(), str(collection))
                for collection in recent_collections
            ),
        )
        canary = format_html(
            '<h2>New collections</h2><div class="row"><ul>{list}</ul></div>',
            list=list_canary,
        )

        response = self.client.get(self.url)
        self.assertContains(response, canary, html=True, count=1)

    def test_recently_active_collections_order(self):
        first_collection = baker.make(
            Collection,
            name="First",
            slug="first",
            visibility=Collection.VisibilityChoices.PUBLIC,
            items_updated_at=datetime(2020, 1, 1, tzinfo=timezone.UTC),
        )
        second_collection = baker.make(
            Collection,
            name="Second",
            slug="second",
            visibility=Collection.VisibilityChoices.PUBLIC,
            items_updated_at=datetime(2021, 1, 1, tzinfo=timezone.UTC),
        )
        third_collection = baker.make(
            Collection,
            name="Third",
            slug="third",
            visibility=Collection.VisibilityChoices.PUBLIC,
            items_updated_at=datetime(2021, 2, 1, tzinfo=timezone.UTC),
        )

        recent_collections = [third_collection, second_collection, first_collection]

        list_canary = format_html_join(
            "",
            '<li><a href="{}">{}</a></li>',
            (
                (collection.get_absolute_url(), str(collection))
                for collection in recent_collections
            ),
        )
        canary = format_html(
            '<h2>Recently active collections</h2><div class="row"><ul>{list}</ul></div>',
            list=list_canary,
        )

        response = self.client.get(self.url)
        self.assertContains(response, canary, html=True, count=1)

    def test_collection_visibility(self):
        collection_content_type = ContentType.objects.get_for_model(Collection)
        view_collection_permission = Permission.objects.get(
            codename="view_collection", content_type=collection_content_type
        )
        standard_user = User.objects.create_user("standard-user")
        viewer = User.objects.create_user("viewer")
        viewer.user_permissions.add(view_collection_permission)

        owner = User.objects.create_user("owner")

        public_collection = baker.make(
            Collection,
            name="Public",
            slug="public",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        private_owned_collection = baker.make(
            Collection,
            name="Private (Owned)",
            slug="private-owned",
            visibility=Collection.VisibilityChoices.PRIVATE,
        )
        private_owned_collection.owners.add(owner)
        private_unowned_collection = baker.make(
            Collection,
            name="Private (Unowned)",
            slug="private-unowned",
            visibility=Collection.VisibilityChoices.PRIVATE,
        )

        CANARY_FORMAT = '<a href="{url}">{collection}</a>'
        public_collection_canary = format_html(
            CANARY_FORMAT,
            url=public_collection.get_absolute_url(),
            collection=str(public_collection),
        )
        private_owned_collection_canary = format_html(
            CANARY_FORMAT,
            url=private_owned_collection.get_absolute_url(),
            collection=str(private_owned_collection),
        )
        private_unowned_collection_canary = format_html(
            CANARY_FORMAT,
            url=private_unowned_collection.get_absolute_url(),
            collection=str(private_unowned_collection),
        )

        with self.subTest("Anonymous users can only see public collections"):
            response = self.client.get(self.url)
            self.assertTrue(response.wsgi_request.user.is_anonymous, "Prerequisite")
            self.assertContains(response, public_collection_canary, html=True)
            self.assertNotContains(response, private_owned_collection_canary, html=True)
            self.assertNotContains(
                response, private_unowned_collection_canary, html=True
            )

        positive_tests = [
            (standard_user, public_collection_canary),
            (owner, public_collection_canary),
            (owner, private_owned_collection_canary),
            (viewer, public_collection_canary),
            (viewer, private_owned_collection_canary),
            (viewer, private_unowned_collection_canary),
        ]

        negative_tests = [
            (standard_user, private_owned_collection_canary),
            (standard_user, private_unowned_collection_canary),
            (owner, private_unowned_collection_canary),
        ]

        for user, canary in positive_tests:
            with self.subTest(user=user):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertContains(response, canary, html=True)

        for user, canary in negative_tests:
            with self.subTest(user=user):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertNotContains(response, canary, html=True)
