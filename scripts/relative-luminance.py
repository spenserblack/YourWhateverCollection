#!/usr/bin/env python3
import argparse
import sys


# HACK: Copied and pasted from utils
def _relative_luminance(*, r: int | float, g: int | float, b: int | float):
    """
    Gets the relative luminance (how bright a color *appears* to be). The return
    value is always within the bounds of the RGB channels.
    """
    return (0.2126 * r) + (0.7152 * g) + (0.0722 * b)


def _parse_hex(hex_code: str):
    cleaned = hex_code.removeprefix("#")
    match len(cleaned):
        case 3:
            short_form = True
        case 6:
            short_form = False
        case _:
            raise ValueError("hex code must be in the format RGB or RRGGBB")

    if short_form:
        short_codes = (int(channel, 16) for channel in cleaned)
        long_codes = [channel | (channel << 4) for channel in short_codes]
    else:
        channel_strings = (cleaned[:2], cleaned[2:4], cleaned[4:])
        long_codes = [int(channel, 16) for channel in channel_strings]
    return long_codes[0], long_codes[1], long_codes[2]


def main():
    parser = argparse.ArgumentParser(
        description="Returns the relative luminance of a hex code color"
    )
    parser.add_argument(
        "color",
        type=_parse_hex,
        help="The hex code. The leading # is optional.",
        metavar="HEX",
    )
    args = parser.parse_args()
    rgb: tuple[int, int, int] = args.color

    relative_luminance = _relative_luminance(r=rgb[0], g=rgb[1], b=rgb[2])
    print("relative luminance:", relative_luminance)

    return 0


if __name__ == "__main__":
    sys.exit(main())
