from pathlib import Path

from django.conf import settings

_VERSION_PATH: Path = settings.BASE_DIR / "VERSION"


def _get_version():
    return _VERSION_PATH.read_text()


_VERSION = _get_version()


def version(request):
    """
    Gets the version of this project.
    """
    if settings.DEBUG:
        version = _get_version()
    else:
        version = _VERSION
    return {"VERSION": version}
