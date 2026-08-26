from django.core.exceptions import ValidationError
from django.test import TestCase

from ..validators import ForbiddenUsernameValidator, UsernameValidator, WordValidator


class TestUsernameValidator(TestCase):
    def test_valid_names(self):
        validator = UsernameValidator()
        valid = ["test", "xyz", "a-123", "I_am_a_user"]

        for username in valid:
            with self.subTest(
                "It should not raise a validation error", username=username
            ):
                validator(username)

    def test_invalid_names(self):
        validator = UsernameValidator()
        invalid = ["-username", "123"]

        for username in invalid:
            with self.subTest("It should raise a validation error", username=username):
                with self.assertRaises(ValidationError):
                    validator(username)


class TestForbiddenUsernameValidator(TestCase):
    def test_invalid_names(self):
        """
        It should raise a validation error.
        """
        # NOTE: This test asserts the stability of the list of invalid names, to ensure
        #       we never accidentally make an invalid name valid.
        validator = ForbiddenUsernameValidator()
        invalid = {
            "-",
            "core",
            "files",
            "log-in",
            "log-out",
            "login",
            "logout",
            "media",
            "redirect",
            "register",
            "settings",
            "sign-up",
            "signup",
            "static",
        }

        for username in invalid:
            with self.subTest("It should raise a validation error", username=username):
                with self.assertRaises(ValidationError):
                    validator(username)

        for word in validator.words:
            with self.subTest("The word should be tested", word=word):
                self.assertIn(word, invalid, "This word should be tested")


class TestWordValidator(TestCase):
    def test_normal_match(self):
        validator = WordValidator(words=["okay", "good"])

        with self.assertRaises(ValidationError):
            validator("bad")

    def test_inverse_match(self):
        words = ["wrong", "bad"]
        validator = WordValidator(words=words, inverse_match=True)

        for word in words:
            with self.subTest("It should raise a validation error", word=word):
                with self.assertRaises(ValidationError):
                    validator(word)
