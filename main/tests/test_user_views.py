from io import BytesIO
from typing import override

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse, reverse_lazy
from django.utils.html import format_html
from model_bakery import baker
from PIL import Image

from main.views import UserModel

from ..models import Collection, Item, User
from . import assets
from .utils import random_password


class TestUserRegister(TestCase):
    url = reverse_lazy("main:register")

    def test_next_is_set(self):
        next_url = reverse("main:collection-list")
        url = format_html("{url}?next={next}", url=self.url, next=next_url)
        CANARY = format_html(
            '<input type="hidden" name="next" id="id_next" value="{next}">',
            next=next_url,
        )

        response = self.client.get(url)
        self.assertContains(response, CANARY, html=True, count=1)

    def test_post_with_next(self):
        PASSWORD = random_password()
        data = {
            "username": "new-user",
            "display_name": "New User",
            "password1": PASSWORD,
            "password2": PASSWORD,
            "next": reverse("main:collection-list"),
        }

        response = self.client.post(self.url, data)
        user = response.wsgi_request.user

        self.assertTrue(user.is_authenticated)

        with self.subTest("It sets the user's attributes"):
            self.assertEqual(user.username, data["username"])
            self.assertEqual(user.display_name, data["display_name"])
            self.assertTrue(user.check_password(PASSWORD))

        with self.subTest("It redirects to the next URL"):
            self.assertRedirects(response, data["next"])

    def test_post_without_next(self):
        PASSWORD = random_password()
        data = {
            "username": "new-user",
            "display_name": "New User",
            "password1": PASSWORD,
            "password2": PASSWORD,
        }

        response = self.client.post(self.url, data)
        user = response.wsgi_request.user

        self.assertTrue(user.is_authenticated)

        with self.subTest("It sets the user's attributes"):
            self.assertEqual(user.username, data["username"])
            self.assertEqual(user.display_name, data["display_name"])
            self.assertTrue(user.check_password(PASSWORD))

        with self.subTest("It redirects to the homepage"):
            self.assertRedirects(response, reverse("main:index"))


class TestUserLogin(TestCase):
    url = reverse_lazy("main:login")

    def test_it_rejects_if_no_user(self):
        response = self.client.post(
            self.url, {"username": "testuser", "password": random_password()}
        )
        form = response.context["form"]
        self.assertFormError(
            form,
            None,
            "Please enter a correct username and password. Note that both fields may be case-sensitive.",
        )

    def test_it_logs_the_user_in(self):
        raw_password = random_password()
        user = User.objects.create_user("testuser")
        user.set_password(raw_password)
        user.save()
        response = self.client.post(
            self.url, {"username": user.username, "password": raw_password}
        )

        self.assertTrue(response.wsgi_request.user.is_authenticated)

        with self.subTest("it redirects to the homepage"):
            self.assertRedirects(response, reverse("main:index"))


class TestUserLogoutView(TestCase):
    url = reverse_lazy("main:logout")

    @override
    def setUp(self):
        self.user = User.objects.create_user("standard-user")
        self.url = reverse("main:logout")

    def test_logout_form(self):
        NEEDLE_FORMAT = '<input type="hidden" name="next" value="{path}">'
        item = baker.make(
            Item,
            collection__visibility=Collection.VisibilityChoices.PUBLIC,
            collection__name="Movies",
            collection__slug="movies",
            visibility=Item.VisibilityChoices.PUBLIC,
            name="Dr. Acula",
            slug="dr-acula",
        )
        urls = [
            reverse("main:index"),
            item.collection.get_absolute_url(),
            item.get_absolute_url(),
        ]

        for url in urls:
            self.client.force_login(self.user)

            with self.subTest(
                "It should render the next address in the logout form", url=url
            ):
                needle = format_html(NEEDLE_FORMAT, path=url)
                response = self.client.get(url)

                self.assertContains(response, needle, html=True, count=1)

            with self.subTest("It should redirect to the next address"):
                response = self.client.post(self.url, {"next": url})
                self.assertRedirects(response, url)

    def test_it_logs_the_user_out(self):
        user = User.objects.create_user("test-user")
        self.client.force_login(user)
        response = self.client.post(self.url)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

        with self.subTest("It redirects to the homepage"):
            self.assertRedirects(response, reverse("main:index"))


class TestUserProfileView(TestCase):
    viewname = "main:profile"
    collection_heading_canary = "<h3>Collections</h3>"

    @override
    def setUp(self):
        super().setUp()
        self.user = User.objects.create_user("test-user")

    def test_user_not_specified_unauthenticated(self):
        response = self.client.get(reverse(self.viewname))
        self.assertRedirects(response, reverse("main:login"))

    def test_user_not_specified_authenticated(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse(self.viewname))
        self.assertContains(response, str(self.user))

    def test_user_specified(self):
        other_user = User.objects.create_user("other-user")
        response = self.client.get(
            reverse(self.viewname, kwargs={"username": other_user.username})
        )
        self.assertContains(response, str(other_user))

    def test_user_title(self):
        CANARY_FORMAT = "<h2>{title}</h2>"

        tests = [
            ("User has a display name", "Test User", "Test User"),
            ("User does not have a display name", "", self.user.username),
        ]

        for message, display_name, title in tests:
            with self.subTest(message, display_name=display_name):
                self.user.display_name = display_name
                self.user.save()
                response = self.client.get(self.user.get_absolute_url())
                canary = format_html(CANARY_FORMAT, title=title)
                self.assertContains(response, canary, html=True, count=1)

    _CHANGE_PICTURE_CANARY = "Change picture"

    def test_viewer_is_anonymous(self):
        response = self.client.get(self.user.get_absolute_url())
        self.assertTrue(response.wsgi_request.user.is_anonymous, "Prerequisite")

        with self.subTest("The change picture button is not visible"):
            self.assertNotContains(response, self._CHANGE_PICTURE_CANARY)

    def test_viewer_is_user(self):
        self.client.force_login(self.user)
        response = self.client.get(self.user.get_absolute_url())

        with self.subTest("The change picture button is visible"):
            self.assertContains(response, self._CHANGE_PICTURE_CANARY, count=1)

    def test_viewer_is_other_user(self):
        other_user = User.objects.create_user("other-user")
        self.client.force_login(other_user)
        response = self.client.get(self.user.get_absolute_url())

        with self.subTest("The change picture button is not visible"):
            self.assertNotContains(response, self._CHANGE_PICTURE_CANARY)

    def test_user_has_email(self):
        EMAIL = "test-user@example.com"
        self.user.email = EMAIL
        self.user.save()
        CANARY = format_html(
            '<dt>Email</dt><dd><a href="mailto:{email}">{email}</a></dd>', email=EMAIL
        )
        response = self.client.get(self.user.get_absolute_url())
        self.assertContains(response, CANARY, html=True, count=1)

    def test_user_does_not_have_email(self):
        CANARY = "<dt>Email</dt>"
        self.assertEqual(self.user.email, "", "Prerequisite")
        response = self.client.get(self.user.get_absolute_url())
        self.assertNotContains(response, CANARY, html=True)

    def test_no_collection(self):
        response = self.client.get(self.user.get_absolute_url())
        self.assertNotContains(response, self.collection_heading_canary)

    def test_collection_visibility(self):
        """
        It shows the user's collections.
        """
        url = self.user.get_absolute_url()
        other_user = User.objects.create_user(username="other-user")
        public_collection = baker.make(
            Collection,
            name="Public",
            slug="public",
            visibility=Collection.VisibilityChoices.PUBLIC,
            owners=[self.user],
        )
        private_collection = baker.make(
            Collection,
            name="Private",
            slug="private",
            visibility=Collection.VisibilityChoices.PRIVATE,
            owners=[self.user],
        )
        shared_private_collection = baker.make(
            Collection,
            name="Private (Shared)",
            slug="private-shared",
            visibility=Collection.VisibilityChoices.PRIVATE,
            owners=[self.user, other_user],
        )

        CANARY_FORMAT = '<a href="{url}">{title}</a>'
        public_collection_canary = format_html(
            CANARY_FORMAT,
            url=public_collection.get_absolute_url(),
            title=str(public_collection),
        )
        private_collection_canary = format_html(
            CANARY_FORMAT,
            url=private_collection.get_absolute_url(),
            title=str(private_collection),
        )
        shared_private_collection_canary = format_html(
            CANARY_FORMAT,
            url=shared_private_collection.get_absolute_url(),
            title=str(shared_private_collection),
        )

        with self.subTest("Anonymous users only see public collections"):
            response = self.client.get(url)
            self.assertTrue(response.wsgi_request.user.is_anonymous, "Prerequisite")
            self.assertContains(
                response, self.collection_heading_canary, html=True, count=1
            )
            self.assertContains(response, public_collection_canary, html=True, count=1)
            self.assertNotContains(response, private_collection_canary, html=True)
            self.assertNotContains(
                response, shared_private_collection_canary, html=True
            )

        positive_tests = [
            (self.user, public_collection_canary),
            (self.user, private_collection_canary),
            (self.user, shared_private_collection_canary),
            (other_user, public_collection_canary),
            (other_user, shared_private_collection_canary),
        ]

        negative_tests = [
            (other_user, private_collection),
        ]

        for user, canary in positive_tests:
            with self.subTest("The collection should be visible", user=user):
                self.client.force_login(user)
                response = self.client.get(url)
                self.assertContains(
                    response, self.collection_heading_canary, html=True, count=1
                )
                self.assertContains(response, canary, html=True, count=1)

        for user, canary in negative_tests:
            with self.subTest("The collection should not be visible", user=user):
                self.client.force_login(user)
                response = self.client.get(url)
                self.assertContains(
                    response, self.collection_heading_canary, html=True, count=1
                )
                self.assertNotContains(response, canary, html=True)


class TestUserProfilePictureUploadView(TestCase):
    @override
    def setUp(self):
        super().setUp()
        self.user = UserModel.objects.create_user("user")
        self.url = reverse(
            "main:profile-picture-upload", kwargs={"username": self.user.username}
        )

    def test_anonymous_user(self):
        response = self.client.get(self.url)
        self.assertTrue(response.wsgi_request.user.is_anonymous, "Prerequisite")
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_not_the_same_user(self):
        other_user = UserModel.objects.create_user("other-user")
        self.client.force_login(other_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)

    def test_delete_button_visibility(self):
        self.client.force_login(self.user)
        canary = format_html(
            '<a class="button danger" href="{url}">Delete</a>',
            url=reverse(
                "main:profile-picture-delete", kwargs={"username": self.user.username}
            ),
        )

        with self.subTest("It should not show if the picture is not set"):
            self.assertNotEqual(self.user.picture.name, "", "Prerequisite")
            self.assertNotEqual(self.user.picture_thumbnail.name, "", "Prerequisite")
            response = self.client.get(self.url)
            self.assertNotContains(response, canary, html=True)

        with self.subTest("It should show when the picture is set"):
            picture = Image.open(BytesIO(assets.get_valid_profile_picture()))
            self.user.set_picture(picture)
            response = self.client.get(self.url)
            self.assertContains(response, canary, html=True, count=1)

    # NOTE: See https://docs.djangoproject.com/en/dev/ref/forms/fields/#imagefield
    def test_post_valid_picture(self):
        self.client.force_login(self.user)
        data = {
            "picture": SimpleUploadedFile("me.png", assets.get_valid_profile_picture())
        }
        response = self.client.post(self.url, data)

        self.user.refresh_from_db()
        self.assertNotEqual(self.user.picture.name, "")
        self.assertNotEqual(self.user.picture_thumbnail.name, "")

        with self.subTest("It redirects to the user's detail page"):
            self.assertRedirects(response, self.user.get_absolute_url())

    def test_post_invalid_picture(self):
        self.client.force_login(self.user)
        # NOTE: See https://docs.djangoproject.com/en/dev/ref/forms/fields/#imagefield
        data = {
            "picture": SimpleUploadedFile(
                "me.png", assets.get_invalid_profile_picture()
            )
        }
        response = self.client.post(self.url, data)

        self.user.refresh_from_db()
        canary = (
            "Profile picture's size must be at least %(width)sx%(height)s pixels"
            % {"width": User.PICTURE_WIDTH, "height": User.PICTURE_HEIGHT}
        )
        self.assertContains(response, canary, html=True, count=1)
        self.assertEqual(self.user.picture.name, "")
        self.assertEqual(self.user.picture_thumbnail.name, "")


class TestUserProfilePictureDeleteView(TestCase):
    @override
    def setUp(self):
        super().setUp()
        self.user = UserModel.objects.create_user("user")
        picture = Image.open(BytesIO(assets.get_valid_profile_picture()))
        self.user.set_picture(picture)
        self.url = reverse(
            "main:profile-picture-delete", kwargs={"username": self.user.username}
        )

    def test_anonymous_user(self):
        response = self.client.get(self.url)
        self.assertTrue(response.wsgi_request.user.is_anonymous, "Prerequisite")
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_not_the_same_user(self):
        other_user = UserModel.objects.create_user("other-user")
        self.client.force_login(other_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)

    def test_post(self):
        self.assertNotEqual(self.user.picture.name, "", "Prerequisite")
        self.assertNotEqual(self.user.picture_thumbnail.name, "", "Prerequisite")
        self.client.force_login(self.user)
        response = self.client.post(self.url)
        self.user.refresh_from_db()

        self.assertEqual(self.user.picture.name, "")
        self.assertEqual(self.user.picture_thumbnail.name, "")

        with self.subTest("It redirects to the user's page"):
            self.assertRedirects(response, self.user.get_absolute_url())
