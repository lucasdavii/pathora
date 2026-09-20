from backend import create_app


class TestConfig:
    TESTING = True
    HOST = "127.0.0.1"
    PORT = 5000
    DEBUG = False
    FRONTEND_ORIGINS = "*"
    REQUEST_TIMEOUT = 1
    WEATHER_CACHE_SECONDS = 600
    OLLAMA_MODEL = "test"
    GROQ_MODEL = "test"
    GEMINI_MODEL = "test"
    GROQ_API_KEY = ""
    GEMINI_API_KEY = ""


def test_frontend_is_served_by_flask():
    client = create_app(TestConfig).test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"ARC" in response.data
    assert client.get("/javascript/api.js").status_code == 200


def test_health_uses_api_envelope():
    client = create_app(TestConfig).test_client()
    response = client.get("/api/health")
    payload = response.get_json()
    assert response.status_code == 200
    assert payload["ok"] is True
    assert payload["data"]["scope"] == "Análise ambiental da dengue em Tianguá"


def test_manual_risk_endpoint():
    client = create_app(TestConfig).test_client()
    response = client.post("/api/risk", json={
        "temperature": 29,
        "humidity": 75,
        "rainfall_mm": 3,
    })
    payload = response.get_json()
    assert response.status_code == 200
    assert payload["data"]["level"] == "alto"


def test_manual_risk_validates_input():
    client = create_app(TestConfig).test_client()
    response = client.post("/api/risk", json={
        "temperature": 29,
        "humidity": 110,
        "rainfall_mm": 0,
    })
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "VALIDATION_ERROR"
