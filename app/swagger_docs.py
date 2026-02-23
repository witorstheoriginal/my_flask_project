from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

DOCS_DIR = Path(__file__).with_name("docs")

try:
    from flasgger import Swagger, swag_from as _swag_from
except ImportError:
    Swagger = None  # type: ignore[assignment]

    def init_swagger(app: Any) -> None:
        # Swagger docs stay disabled if flasgger is not installed.
        return None

    def swag_from_doc(filename: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            return func

        return decorator
else:
    def init_swagger(app: Any) -> None:
        app.config.setdefault(
            "SWAGGER",
            {
                "title": "My HTTP API",
                "uiversion": 3,
                "swagger_ui_css": "https://unpkg.com/swagger-ui-dist/swagger-ui.css",
                "swagger_ui_bundle_js": "https://unpkg.com/swagger-ui-dist/swagger-ui-bundle.js",
                "swagger_ui_standalone_preset_js": (
                    "https://unpkg.com/swagger-ui-dist/swagger-ui-standalone-preset.js"
                ),
                "ui_params": {
                    "syntaxHighlight": {
                        "activated": True,
                        "theme": "agate",
                    }
                },
            },
        )
        Swagger(app)

    def swag_from_doc(filename: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        return _swag_from(str(DOCS_DIR / filename))
