import pytest
from fastapi.testclient import TestClient
import numpy as np

import main as app

# Usa TestClient para não precisar rodar o servidor separadamente
tc = TestClient(app.app)


# Payload de exemplo padrão
def make_payload(missing_bmi=False):
    payload = {
        "gender": "female",
        "age": 67.0,
        "hypertension": 0,
        "heart_disease": 1,
        "ever_married": "Yes",
        "work_type": "private",
        "Residence_type": "Urban",
        "avg_glucose_level": 228.69,
        "bmi": None if missing_bmi else 36.6,
        "smoking_status": "formerly smoked",
    }
    return payload


# Testa health endpoint


def test_health():
    response = tc.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["model_loaded"] is True
    assert data["preprocessors_loaded"]["scaler"] is True
    assert data["preprocessors_loaded"]["imputer"] is True
    assert data["preprocessors_loaded"]["encoder"] is True


# Testa predição com BMI fornecido
def test_prediction_with_bmi(monkeypatch):
    # Força logit baixo
    class DummyModel:
        def predict(self, X):
            return [-2]

    monkeypatch.setattr(app, "model", DummyModel())

    response = tc.post("/predict", json=make_payload())
    assert response.status_code == 200
    r = response.json()
    expected = 1 / (1 + np.exp(2))
    assert pytest.approx(r["stroke_probability"], rel=1e-2) == expected
    assert r["stroke_risk"] == "Baixo"
    assert r["prediction"] == 0


# Testa predição com BMI ausente -> imputação


def test_prediction_missing_bmi(monkeypatch):
    class DummyModel:
        def predict(self, X):
            return [0]

    monkeypatch.setattr(app, "model", DummyModel())

    response = tc.post("/predict", json=make_payload(missing_bmi=True))
    assert response.status_code == 200
    r = response.json()
    # Para logit 0, proba = 0.5, considerado 'Alto'
    assert pytest.approx(r["stroke_probability"], rel=1e-2) == 0.5
    assert r["stroke_risk"] == "Alto"
    assert r["prediction"] == 1


# Testa erro quando modelo não carregado
def test_predict_no_model(monkeypatch):
    monkeypatch.setattr(app, "model", None)
    response = tc.post("/predict", json=make_payload())
    assert response.status_code == 500
    assert "Modelo não carregado" in response.text
