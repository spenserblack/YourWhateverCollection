from django.test import TestCase
from django.urls import reverse, reverse_lazy
from model_bakery import baker

from ..models import User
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


class TestUserLogout(TestCase):
    url = reverse_lazy("main:logout")

    def test_it_logs_the_user_out(self):
        user = baker.make(User)
        self.client.force_login(user)
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("main:index"))
