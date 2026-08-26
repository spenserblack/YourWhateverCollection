"""
Test utilities.
"""

__all__ = ("random_password",)
import random

_PASSWORD_CHARS = list(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890-=!@#$%^&*()_+"
)


def random_password(*, length=10):
    """
    Generates a randomized string. Useful for passwords in tests, to help prevent a
    security issue that could be caused if a contributor makes the mistake of using
    the same test password in both code and a deployed instance.
    """
    chars = random.choices(_PASSWORD_CHARS, k=length)
    return "".join(chars)
