"""
Provides utilities for color processing.
"""

__all__ = ("relative_luminance",)


def relative_luminance(*, r: int | float, g: int | float, b: int | float):
    """
    Gets the relative luminance (how bright a color *appears* to be). The return
    value is always within the bounds of the RGB channels.
    """
    return (0.2126 * r) + (0.7152 * g) + (0.0722 * b)
