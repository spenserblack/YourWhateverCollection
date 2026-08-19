"""
Provides utilities for generating a simple image.
"""

__all__ = ("identicon",)

from random import Random

from PIL import Image, ImageDraw

from .color import relative_luminance

_WHITE = (255, 255, 255)
_BLACK = (0, 0, 0)


def identicon(width: int, height: int, pixel_size: int, seed: str | int):
    if width % pixel_size != 0:
        raise ValueError("width must be divisible by pixel_size")
    if height % pixel_size != 0:
        raise ValueError("height must be divisible by pixel_size")

    random = Random(seed)

    def _random_channel():
        """
        Gets a random 8-bit color channel.
        """
        return random.randint(0, 0xFF)

    r = _random_channel()
    g = _random_channel()
    b = _random_channel()

    fg = (r, g, b)
    fg_is_bright = relative_luminance(r=r, g=g, b=b) > 127
    bg = _BLACK if fg_is_bright else _WHITE

    identicon = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(identicon, "RGB")

    # NOTE: We're going for left-right symmetry, so we only need to iterate through half
    #       of the x-axis.
    for col in range(0, width // 2, pixel_size):
        for row in range(0, height, pixel_size):
            if random.getrandbits(1) == 0:
                left_rectangle = (col, row, col + pixel_size, row + pixel_size)
                right_rectangle = (
                    width - col - pixel_size,
                    row,
                    width - col,
                    row + pixel_size,
                )
                for bounds in (left_rectangle, right_rectangle):
                    draw.rectangle(bounds, fill=fg)
    return identicon
