from django.test import TestCase

from ..utils.color import relative_luminance


class TestRelativeLuminance(TestCase):
    def test_relative_luminance(self):
        bright_tests = [
            (0, 255, 0),
            (255, 255, 255),
            (255, 128, 0),
        ]
        dark_tests = [
            (0, 0, 0),
            (0, 0, 255),
            (255, 0, 255),
        ]

        for rgb in bright_tests:
            kwargs = dict(zip("rgb", rgb))
            with self.subTest("The color is bright", **kwargs):
                self.assertGreaterEqual(relative_luminance(**kwargs), 128)

        for rgb in dark_tests:
            kwargs = dict(zip("rgb", rgb))
            with self.subTest("The color is dark", **kwargs):
                self.assertLessEqual(relative_luminance(**kwargs), 128)
