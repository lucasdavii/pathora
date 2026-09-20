"""Contrato HTTP da ARC ARC."""

from flask import Blueprint, current_app, jsonify, request

from backend.services.ai import answer_question
from backend.services.risk import calculate_environmental_risk
from backend.services.weather import get_weather


api = Blueprint("api", __name__)


def success(data, status=200):
    return jsonify({"ok": True, "data": data, "error": None}), status


def failure(code, message, status):
    return jsonify({
        "ok": False,
        "data": None,
        "error": {"code": code, "message": message},
    }), status


def dashboard_data(force_refresh=False):
    weather = get_weather(
        timeout=current_app.config["REQUEST_TIMEOUT"],
        cache_seconds=current_app.config["WEATHER_CACHE_SECONDS"],
        force_refresh=force_refresh,
    )
    risk = calculate_environmental_risk(
        weather["temperature"],
        weather["humidity"],
        weather["rainfall_mm"],
    )
    return {
        "project": "ARC",
        "disease": "Dengue",
        "weather": weather,
        "risk": risk,
        "disclaimer": (
            "O índice não substitui dados oficiais nem decisões de saúde pública."
        ),
    }


@api.get("/health")
def health():
    return success({
        "status": "online",
        "service": "ARC API",
        "scope": "Análise ambiental da dengue em Tianguá",
        "ai": {
            "local": True,
            "ollama_configured": bool(current_app.config["OLLAMA_MODEL"]),
            "groq": bool(current_app.config["GROQ_API_KEY"]),
            "gemini": bool(current_app.config["GEMINI_API_KEY"]),
        },
    })


@api.get("/dashboard")
def dashboard():
    refresh = request.args.get("refresh", "").lower() in {"1", "true", "yes"}
    return success(dashboard_data(refresh))


@api.post("/risk")
def risk():
    payload = request.get_json(silent=True) or {}
    try:
        result = calculate_environmental_risk(
            payload.get("temperature"),
            payload.get("humidity"),
            payload.get("rainfall_mm", 0),
        )
    except ValueError as exc:
        return failure("VALIDATION_ERROR", str(exc), 400)
    return success(result)


@api.post("/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    try:
        panel = dashboard_data()
        context = (
            f"Cidade: {panel['weather']['city']}; "
            f"temperatura: {panel['weather']['temperature']} °C; "
            f"umidade: {panel['weather']['humidity']}%; "
            f"precipitação: {panel['weather']['rainfall_mm']} mm; "
            f"nível: {panel['risk']['level']}; "
            f"fonte: {panel['weather']['source']}."
        )
        answer = answer_question(
            payload.get("message"),
            payload.get("history", []),
            str(payload.get("mode", "auto")).lower(),
            context,
            current_app.config,
        )
    except ValueError as exc:
        return failure("VALIDATION_ERROR", str(exc), 400)
    except RuntimeError as exc:
        return failure("AI_UNAVAILABLE", str(exc), 503)
    return success({"answer": answer, "mode": payload.get("mode", "auto")})
