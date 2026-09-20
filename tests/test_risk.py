import pytest

from backend.services.risk import calculate_environmental_risk


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ((18, 40, 0), "baixo"),
        ((25, 65, 0), "medio"),
        ((29, 75, 3), "alto"),
    ],
)
def test_risk_levels(values, expected):
    result = calculate_environmental_risk(*values)
    assert result["level"] == expected
    assert result["max_score"] == 6
    assert result["factors"]
    assert result["actions"]


def test_risk_rejects_invalid_humidity():
    with pytest.raises(ValueError, match="entre 0 e 100"):
        calculate_environmental_risk(29, 120, 2)


def test_risk_explains_its_limits():
    result = calculate_environmental_risk(29, 75, 3)
    methodology = result["methodology"].lower()
    assert "não é previsão de casos" in methodology
    assert "alerta oficial" in methodology
    assert "não é previsão" in result["methodology"].lower()
