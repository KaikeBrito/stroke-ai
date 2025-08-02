# src/api/test_api.py
import sys
from pathlib import Path

# Adiciona o diretório 'src' ao path para que o Python encontre o pacote 'api'
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from fastapi.testclient import TestClient
from api.main import app, get_model_assets

# --- Constants ---
PREDICT_ENDPOINT = "/predict"

# --- Mocking Dependencies ---

# Classe mock que simula o ModelLoader com comportamento previsível
class MockModelLoader:
    def __init__(self, model_works=True, proba_value=0.85):
        if not model_works:
            self.model = None
            self.scaler = None
            self.imputer = None
            self.encoder = None
            self.features_expected = []
        else:
            # Simula o método predict_proba para retornar um valor fixo
            class DummyModel:
                def predict_proba(self, X):
                    return [[1 - proba_value, proba_value]]

            # Mocks mais robustos para os pré-processadores
            class DummyPreprocessor:
                def transform(self, data):
                    # Simplesmente retorna os dados como estão, pois não estamos testando a transformação
                    return data
                def get_feature_names_out(self, columns):
                    # Retorna nomes de features dummy para o encoder
                    return [f"{col}_mock" for col in columns]

            self.model = DummyModel()
            self.scaler = DummyPreprocessor()
            self.imputer = DummyPreprocessor()
            self.encoder = DummyPreprocessor()
            # A lista de features precisa conter as colunas que o pré-processamento cria
            self.features_expected = [
                "age", "hypertension", "heart_disease", "ever_married",
                "Residence_type", "avg_glucose_level", "bmi",
                "gender_mock", "work_type_mock", "smoking_status_mock"
            ]

# --- Test Client ---
client = TestClient(app)

# --- Test Payload ---
def make_payload(missing_bmi=False):
    """Função auxiliar para criar um payload válido."""
    payload = {
        "gender": "female", "age": 67.0, "hypertension": 0, "heart_disease": 1,
        "ever_married": "Yes", "work_type": "private", "Residence_type": "Urban",
        "avg_glucose_level": 228.69, "bmi": 36.6, "smoking_status": "formerly smoked",
    }
    if missing_bmi:
        payload["bmi"] = None
    return payload

# --- Tests ---

def test_health_check():
    app.dependency_overrides[get_model_assets] = lambda: MockModelLoader(model_works=True)
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["model_loaded"] is True
    app.dependency_overrides.clear()

def test_prediction_high_risk():
    app.dependency_overrides[get_model_assets] = lambda: MockModelLoader(proba_value=0.85)
    response = client.post(PREDICT_ENDPOINT, json=make_payload())
    assert response.status_code == 200
    data = response.json()
    assert data["stroke_probability"] == pytest.approx(0.85)
    assert data["stroke_risk"] == "Alto"
    assert data["prediction"] == 1
    app.dependency_overrides.clear()

def test_prediction_low_risk():
    app.dependency_overrides[get_model_assets] = lambda: MockModelLoader(proba_value=0.12)
    response = client.post(PREDICT_ENDPOINT, json=make_payload(missing_bmi=True))
    assert response.status_code == 200
    data = response.json()
    assert data["stroke_probability"] == pytest.approx(0.12)
    assert data["stroke_risk"] == "Baixo"
    assert data["prediction"] == 0
    app.dependency_overrides.clear()

def test_prediction_model_not_loaded():
    app.dependency_overrides[get_model_assets] = lambda: MockModelLoader(model_works=False)
    response = client.post(PREDICT_ENDPOINT, json=make_payload())
    assert response.status_code == 503
    assert "Modelo não está disponível" in response.json()["detail"]
    app.dependency_overrides.clear()
