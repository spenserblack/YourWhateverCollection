from django.test import TestCase
from django.urls import reverse_lazy
from model_bakery import baker

from ..models import User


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
        user = baker.make(User)
        self.client.force_login(user)
        response = self.client.get(self.url)

        with self.subTest("The logout button is visible"):
            self.assertContains(response, self._LOGOUT_CANARY)

        with self.subTest("The login button is not visible"):
            self.assertNotContains(response, self._LOGIN_CANARY)

        with self.subTest("The register button is not visible"):
            self.assertNotContains(response, self._REGISTER_CANARY)
