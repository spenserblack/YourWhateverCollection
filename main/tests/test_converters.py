from django.test import TestCase

from ..converters import MultiplePkAndSlugConverter


class TestMultiplePkAndSlugConverter(TestCase):
    converter_class = MultiplePkAndSlugConverter

    def test_to_python(self):
        converter = self.converter_class()
        tests = [
            ("123-test-name", [(123, "test-name")]),
            (
                "123-test-name/456-test-2/789-test-deeply-nested",
                [(123, "test-name"), (456, "test-2"), (789, "test-deeply-nested")],
            ),
        ]

        for value, expected in tests:
            with self.subTest(value=value):
                self.assertEqual(converter.to_python(value), expected)

    def test_to_url(self):
        converter = self.converter_class()
        tests = [
            ([(123, "test-name")], "123-test-name"),
            (
                [(123, "test-name"), (456, "test-2"), (789, "test-deeply-nested")],
                "123-test-name/456-test-2/789-test-deeply-nested",
            ),
        ]

        for value, expected in tests:
            with self.subTest(value=value):
                self.assertEqual(converter.to_url(value), expected)
