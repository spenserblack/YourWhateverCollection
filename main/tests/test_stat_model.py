from decimal import Decimal
from typing import Any

from django.test import TestCase
from model_bakery import baker

from ..models import (
    Stat,
    StatDate,
    StatDateTime,
    StatDefinition,
    StatFiveStarRating,
    StatInteger,
    StatLargeText,
    StatSmallText,
    StatTime,
    StatUrl,
)


class TestStat(TestCase):
    def test_reverse_relation_name(self):
        tests: list[tuple[Any, str]] = [
            (
                baker.make(StatDate, definition__kind=StatDefinition.KindChoices.DATE),
                "date",
            ),
            (
                baker.make(
                    StatDateTime, definition__kind=StatDefinition.KindChoices.DATETIME
                ),
                "datetime",
            ),
            (
                baker.make(
                    StatFiveStarRating,
                    definition__kind=StatDefinition.KindChoices.FIVE_STAR_RATING,
                ),
                "five_star_rating",
            ),
            (
                baker.make(
                    StatInteger, definition__kind=StatDefinition.KindChoices.INTEGER
                ),
                "integer",
            ),
            (
                baker.make(
                    StatLargeText,
                    definition__kind=StatDefinition.KindChoices.LARGE_TEXT,
                ),
                "large_text",
            ),
            (
                baker.make(
                    StatSmallText,
                    definition__kind=StatDefinition.KindChoices.SMALL_TEXT,
                ),
                "small_text",
            ),
            (
                baker.make(StatTime, definition__kind=StatDefinition.KindChoices.TIME),
                "time",
            ),
            (
                baker.make(StatUrl, definition__kind=StatDefinition.KindChoices.URL),
                "url",
            ),
        ]

        for instance, expected in tests:
            with self.subTest(instance.__class__.__name__):
                stat = Stat.objects.get(pk=instance.pk)
                self.assertEqual(stat.get_reverse_relation_name(), expected)

    def test_reverse_relation_value(self):
        tests: list[tuple[Any, Any]] = [
            (
                baker.make(
                    StatFiveStarRating,
                    definition__kind=StatDefinition.KindChoices.FIVE_STAR_RATING,
                    value=Decimal("3.5"),
                ),
                Decimal("3.5"),
            ),
            (
                baker.make(
                    StatInteger,
                    definition__kind=StatDefinition.KindChoices.INTEGER,
                    value=9001,
                ),
                9001,
            ),
            (
                baker.make(
                    StatSmallText,
                    definition__kind=StatDefinition.KindChoices.SMALL_TEXT,
                    value="Hello, World!",
                ),
                "Hello, World!",
            ),
        ]

        for instance, expected in tests:
            with self.subTest(instance.__class__.__name__):
                stat = Stat.objects.get(pk=instance.pk)
                self.assertEqual(stat.get_reverse_relation_value(), expected)
