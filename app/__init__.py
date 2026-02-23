from __future__ import annotations

from flask import Flask

from .config import configure_app
from .swagger_docs import init_swagger


def create_app() -> Flask:
    app = Flask(__name__)
    configure_app(app)
    app.json.sort_keys = bool(app.config.get("JSON_SORT_KEYS", False))
    init_swagger(app)

    from .routes import bp as api_bp

    app.register_blueprint(api_bp)
    return app
