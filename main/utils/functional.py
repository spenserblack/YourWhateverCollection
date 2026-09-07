"""
Utilities for functional programming.
"""

__all__ = ("identity", "noop")

from typing import TypeVar

T = TypeVar("T")


def identity[T](value: T) -> T:
    """
    Returns the value passed to it. Useful if a function takes a callable to map a
    value that shouldn't be transformed.
    """
    return value


def noop(*args, **kwargs):
    """
    Does nothing.
    """
    pass
