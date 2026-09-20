"""Fábrica da aplicação ARC."""

from pathlib import Path

from flask import Flask, request, send_from_directory
from backend.config import Config
from backend.routes.api import api


PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"


def create_app(config_object=Config):
    app = Flask(
        __name__,
        static_folder=str(FRONTEND_DIR),
        static_url_path="",
    )
    app.config.from_object(config_object)
    app.register_blueprint(api, url_prefix="/api")

    @app.after_request
    def add_cors_headers(response):
        origin = request.headers.get("Origin")
        allowed = app.config["FRONTEND_ORIGINS"]
        if origin and (allowed == "*" or origin in allowed):
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Vary"] = "Origin"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type"
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        return response

    @app.get("/")
    def index():
        return send_from_directory(FRONTEND_DIR / "html", "index.html")

    @app.get("/html/<path:filename>")
    def html_page(filename):
        return send_from_directory(FRONTEND_DIR / "html", filename)
    @app.get("/index.html")
    @app.get("/modulo-ia.html")
    @app.get("/mapa-risco.html")
    @app.get("/entrar.html")
    @app.get("/cadastro.html")
    def friendly_page():
        return send_from_directory(FRONTEND_DIR / "html", request.path.lstrip("/"))


    @app.get("/health")
    def legacy_health():
        return {
            "status": "online",
            "service": "ARC API",
            "api_health": "/api/health",
        }

    return app
