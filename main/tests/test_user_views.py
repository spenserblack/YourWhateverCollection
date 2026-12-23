from typing import override

from django.test import TestCase
from django.urls import reverse, reverse_lazy
from django.utils.html import format_html
from model_bakery import baker

from ..models import Collection, Item, User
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
