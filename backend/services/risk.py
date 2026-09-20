"""Índice transparente de atenção ambiental da ARC."""

from typing import Any


def _number(value: Any, field: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} deve ser um número.") from exc


def calculate_environmental_risk(
    temperature: Any,
    humidity: Any,
    rainfall_mm: Any = 0,
) -> dict:
    """Classifica sinais ambientais sem afirmar que prevê casos de dengue."""
    temperature = _number(temperature, "temperatura")
    humidity = _number(humidity, "umidade")
    rainfall_mm = _number(rainfall_mm, "precipitação")

    if not -10 <= temperature <= 60:
        raise ValueError("Temperatura fora do intervalo aceito.")
    if not 0 <= humidity <= 100:
        raise ValueError("Umidade deve estar entre 0 e 100.")
    if not 0 <= rainfall_mm <= 1000:
        raise ValueError("Precipitação fora do intervalo aceito.")

    score = 0
    factors = []

    if 24 <= temperature <= 32:
        score += 2
        factors.append("temperatura entre 24 °C e 32 °C")
    elif 20 <= temperature < 24 or 32 < temperature <= 35:
        score += 1
        factors.append("temperatura em faixa de atenção")

    if humidity >= 70:
        score += 2
        factors.append("umidade igual ou superior a 70%")
    elif humidity >= 60:
        score += 1
        factors.append("umidade igual ou superior a 60%")

    if rainfall_mm >= 2:
        score += 2
        factors.append(f"precipitação acumulada de {rainfall_mm:.1f} mm nas últimas 24h")
    elif rainfall_mm > 0:
        score += 1
        factors.append(f"registro de {rainfall_mm:.1f} mm nas últimas 24h")

    if score >= 5:
        level = "alto"
        summary = "As condições ambientais estão em nível alto de atenção."
        actions = [
            "Priorizar a vistoria de recipientes e áreas com água acumulada.",
            "Reforçar a comunicação preventiva na comunidade.",
            "Acompanhar a evolução do índice nas próximas leituras.",
        ]
    elif score >= 3:
        level = "medio"
        summary = "As condições ambientais estão em nível moderado de atenção."
        actions = [
            "Manter vistorias preventivas.",
            "Eliminar possíveis criadouros.",
            "Acompanhar chuva e umidade nas próximas leituras.",
        ]
    else:
        level = "baixo"
        summary = "As condições ambientais estão em nível baixo de atenção."
        actions = [
            "Manter as ações básicas de prevenção.",
            "Continuar o monitoramento periódico.",
            "Eliminar água parada mesmo em períodos de menor atenção.",
        ]

    return {
        "level": level,
        "score": score,
        "max_score": 6,
        "summary": summary,
        "factors": factors or ["Nenhum fator ambiental de atenção foi identificado."],
        "actions": actions,
        "methodology": (
            "Índice de favorabilidade ambiental. "
            "Não é previsão de casos, diagnóstico ou alerta oficial."
        ),
    }
