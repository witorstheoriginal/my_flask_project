from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from flask import Flask


class Config:
    JSON_SORT_KEYS = False
    LASTFM_USERNAME = ""
    LASTFM_API_KEY = ""


def load_env_file(path: str = ".env") -> dict[str, str]:
    env_path = Path(path)
    if not env_path.exists():
        return {}

    values: dict[str, str] = {}
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        values[key] = value

    return values


def _get_env_value(name: str, file_values: dict[str, str], default: str = "") -> str:
    env_value = os.getenv(name)
    if env_value:
        return env_value

    return file_values.get(name, default)


def configure_app(app: Flask) -> None:
    app.config.from_object(Config)

    file_values = load_env_file()
    app.config["LASTFM_USERNAME"] = _get_env_value("LASTFM_USERNAME", file_values)
    app.config["LASTFM_API_KEY"] = _get_env_value("LASTFM_API_KEY", file_values)


def load_tracked_artists() -> list[str]:
    artists_path = Path(__file__).with_name("tracked_artists.txt")
    return [line for line in artists_path.read_text(encoding="utf-8").splitlines() if line]
