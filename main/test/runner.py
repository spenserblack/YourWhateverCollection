__all__ = ("TemporaryMediaRootRunner",)

from tempfile import TemporaryDirectory
from typing import override

from django.conf import settings
from django.test.runner import DiscoverRunner


class TemporaryMediaRootRunner(DiscoverRunner):
    """
    Custom test runner that overrides the ``MEDIA_ROOT`` to a temporary folder and
    then cleans it up.
    """

    # NOTE: See https://docs.djangoproject.com/en/dev/topics/testing/advanced/#defining-a-test-runner

    @override
    def setup_test_environment(self, **kwargs):
        self._old_media_root = settings.MEDIA_ROOT
        self._temp_dir = TemporaryDirectory(
            prefix="YourWhateverCollection_", suffix="_test"
        )
        settings.MEDIA_ROOT = self._temp_dir.name
        super().setup_test_environment(**kwargs)

    @override
    def teardown_test_environment(self, **kwargs):
        settings.MEDIA_ROOT = self._old_media_root
        super().teardown_test_environment(**kwargs)
        self._temp_dir.cleanup()
