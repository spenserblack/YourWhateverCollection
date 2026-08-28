"""
Path converters for the URL dispatcher.
"""

# NOTE: See https://docs.djangoproject.com/en/6.1/topics/http/urls/
__all__ = ("MultiplePkAndSlugConverter",)

from collections.abc import Iterable


class MultiplePkAndSlugConverter:
    """
    A converter for multiple primary keys and slugs.

    Example: ``123-my-record/456-nested-record/789-deeply-nested-record``
    """

    # TODO: Can this cause ReDoS or some other attack from a carefully crafted URL?
    regex = r"\d+-[a-zA-Z0-9_-]+(?:\/\d+-[a-zA-Z0-9_-]+)*"

    def to_python(self, value: str):
        pks_and_slugs = value.split("/")
        split_pks_and_slugs = map(lambda s: s.split("-", 1), pks_and_slugs)
        return [
            (int(pk_and_slug[0], 10), pk_and_slug[1])
            for pk_and_slug in split_pks_and_slugs
        ]

    def to_url(self, value: Iterable[tuple[int, str]]):
        pks_and_slugs = map(lambda t: f"{t[0]}-{t[1]}", value)
        return "/".join(pks_and_slugs)
