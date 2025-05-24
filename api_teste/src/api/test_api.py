# test_client.py
from fastapi.testclient import TestClient
import requests
import json

import main as app  # aponta para app.py

client = TestClient(app.app)

BASE_URL = "http://localhost:8000"

def test_health():
    """Testa o endpoint /health via TestClient"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["model_loaded"] is True
    assert data["preprocessors_loaded"]["scaler"] is True
    assert data["preprocessors_loaded"]["imputer"] is True
    assert data["preprocessors_loaded"]["encoder"] is True


def test_prediction():
    """Testar o endpoint de previsão com um exemplo"""
    # Dados de teste
    test_data = {
        "gender": "female",
        "age": 67.0,
        "hypertension": 0,
        "heart_disease": 1,
        "ever_married": "Yes",
        "work_type": "private",
        "Residence_type": "Urban",
        "avg_glucose_level": 228.69,
        "bmi": 36.6,
        "smoking_status": "formerly smoked",
    }

    # Fazer requisição de previsão
    print("=== Teste de Previsão ===")
    print(f"Enviando dados: {json.dumps(test_data, indent=2)}")

    try:
        response = requests.post(f"{BASE_URL}/predict", json=test_data)

        # Imprimir resultados
        if response.status_code == 200:
            result = response.json()
            print("\nPrevisão bem-sucedida!")
            print(f"Probabilidade de AVC: {result['stroke_probability']:.4f}")
            print(f"Nível de Risco: {result['stroke_risk']}")
            print(f"Previsão Binária (1=AVC, 0=Sem AVC): {result['prediction']}")
        else:
            print(f"\nErro: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"\nErro ao conectar à API: {str(e)}")


def test_missing_bmi():
    """Testar o endpoint de previsão com BMI ausente"""
    test_data = {
        "gender": "male",
        "age": 56.0,
        "hypertension": 1,
        "heart_disease": 0,
        "ever_married": "Yes",
        "work_type": "self-employed",
        "Residence_type": "Rural",
        "avg_glucose_level": 105.92,
        "bmi": None,  # BMI ausente
        "smoking_status": "smokes",
    }

    print("\n=== Teste com BMI Ausente ===")
    print(f"Enviando dados: {json.dumps(test_data, indent=2)}")

    try:
        response = requests.post(f"{BASE_URL}/predict", json=test_data)

        if response.status_code == 200:
            result = response.json()
            print("\nPrevisão bem-sucedida!")
            print(f"Probabilidade de AVC: {result['stroke_probability']:.4f}")
            print(f"Nível de Risco: {result['stroke_risk']}")
            print(f"Previsão Binária (1=AVC, 0=Sem AVC): {result['prediction']}")
        else:
            print(f"\nErro: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"\nErro ao conectar à API: {str(e)}")


if __name__ == "__main__":
    print("Testando a API de Previsão de AVC...")
    test_health()
    test_prediction()
    test_missing_bmi()
