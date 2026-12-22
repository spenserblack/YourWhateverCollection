"""
Provides a wrapper for environment variables.
"""

__all__ = ("Env",)
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any, final

import dotenv


@final
class Env:
    """
    Wraps the environment.

    >>> Env.load_dotenv("path/to/.env")
    >>> env = Env({"DEBUG": Env.as_bool}, "APP_NAME")

    >>> # Reads from APP_NAME_SECRET_KEY, raises an error if it is not found.
    >>> env["SECRET_KEY"]  # "my-secret"
    >>> # Reads from APP_NAME_DEBUG, passing the value to Env.as_bool if it exists.
    >>> env.get("DEBUG", False)  # True | False
    """

    def __init__(
        self,
        converters: dict[str, Callable[[str], Any]] | None = None,
        namespace: str | None = None,
    ):
        """
        Initializes the environment.

        ``converters`` maps a environment variable name to a function that will convert
        it to another value.

        ```namespace`` is an optional value that will namespace environment variable lookups.
        """
        if namespace:
            self._prefix = f"{namespace}_"
        else:
            self._prefix = ""
        self._converters = converters or {}

    @classmethod
    def load_dotenv(cls, path: str | Path, *more_paths: str | Path):
        all_paths = [path, *more_paths]
        for dotenv_path in all_paths:
            dotenv.load_dotenv(dotenv_path)

    def _namespaced_key(self, key: str) -> str:
        return self._prefix + key

    def _convert(self, namespaced_key: str, value: str) -> Any:
        if namespaced_key in self._converters:
            return self._converters[namespaced_key](value)
        return value

    def __getitem__(self, key: str) -> Any:
        """
        Gets the value, attempting to run it through a converter if needed.
        """
        namespaced_key = self._namespaced_key(key)
        value = os.environ[namespaced_key]
        return self._convert(namespaced_key, value)

    def get(self, key: str, default: Any = None) -> Any:
        try:
            return self[key]
        except KeyError:
            return default

    def database_engine(self, key: str | None = None):
        if key is None:
            key = "DATABASE_ENGINE"

        # NOTE: This will need to be revised if 3rd-party backends are ever supported.
        engine_name = self[key]
        return f"django.db.backends.{engine_name}"

    _DATABASE_SETTING_KEYS = ("NAME", "USER", "PASSWORD", "HOST", "PORT")
    _DATABASE_NOT_LOCAL_SETTING_KEYS = ("HOST", "PORT")

    def database(self, base_dir: Path):
        """
        Creates a database dictionary. Uses the keys ``DATABASE_ENGINE``,
        ``DATABASE_NAME``, ``DATABASE_USER``, ``DATABASE_PASSWORD``, ``DATABASE_HOST``,
        and ``DATABASE_PORT`` to set the entries. Any environment variable that resolves
        to ``None`` is excluded from the dictionary. The keys ``DATABASE_ENGINE`` and
        ``DATABASE_NAME`` are required.

        There is a special case where ``DATABASE_NAME`` resolves to a path relative to
        ``base_dir`` if the host and port are not set.

        See https://docs.djangoproject.com/en/dev/ref/settings/#databases for more
        information.
        """
        engine = self.database_engine()
        database_setting_pairs = map(
            lambda key: (key, self.get(f"DATABASE_{key}")), self._DATABASE_SETTING_KEYS
        )
        database = {
            key: value for key, value in database_setting_pairs if value is not None
        }
        database["ENGINE"] = engine
        if any(key not in database for key in self._DATABASE_NOT_LOCAL_SETTING_KEYS):
            database["NAME"] = base_dir / database["NAME"]
        return database

    _BOOL_ENV_VALUES = {
        "0": False,
        "false": False,
        "1": True,
        "true": True,
    }

    @classmethod
    def as_bool(cls, value: str) -> bool:
        """
        Converts ``"0"`` and ``"false"`` to ``False``, and ``"1"`` and ``"true"`` to
        ``True``. Other values will raise a ``ValueError``.
        """
        if value in cls._BOOL_ENV_VALUES:
            return cls._BOOL_ENV_VALUES[value]
        expected = list(cls._BOOL_ENV_VALUES.keys())
        raise ValueError(f"Expected value to be one of {expected}")

    @classmethod
    def as_int(cls, value: str) -> int:
        return int(value)

    @classmethod
    def create_as_list(
        cls, map_item: Callable[[str], Any] | None = None, separator: str = ","
    ):
        """
        Creates a converter that transforms a string into a list of values, with
        ``map_item`` called on each value. If ``map_item`` is ``None``, the string is
        simply split on the separator without any transformation.
        """
        if map_item is None:

            def as_list(value: str):
                return value.split(separator)

        else:

            def as_list(value: str):
                return [map_item(item) for item in value.split(separator)]

        return as_list
