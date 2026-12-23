from typing import override

from django.test import TestCase
from django.urls import reverse, reverse_lazy
from django.utils.html import format_html
from model_bakery import baker

from ..models import Collection, Item, User
from .utils import random_password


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
        user = baker.make(User, username="testuser")
        user.set_password(raw_password)
        user.save()
        response = self.client.post(
            self.url, {"username": user.username, "password": raw_password}
        )
        self.assertRedirects(response, reverse("main:index"))


class TestUserLogoutView(TestCase):
    url = reverse_lazy("main:logout")

    @override
    def setUp(self):
        self.user = baker.make(User, username="standard-user")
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
        user = baker.make(User)
        self.client.force_login(user)
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("main:index"))
