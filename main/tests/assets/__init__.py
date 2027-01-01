"""
Module for interacting with test assets.
"""

__all__ = ("get_valid_profile_picture", "get_invalid_profile_picture")

from pathlib import Path

_DIR = Path(__file__).resolve().parent


def _read_binary_asset(name: str):
    with open(_DIR / name, "rb") as fp:
        return fp.read()


def get_valid_profile_picture():
    return _read_binary_asset("valid-profile-picture.png")


def get_invalid_profile_picture():
    return _read_binary_asset("invalid-profile-picture.png")
