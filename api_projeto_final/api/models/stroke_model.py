import joblib
import pandas as pd
import numpy as np
import logging
from api.models.preprocessing import Preprocessor
from api.schemas.stroke_schema import PatientData, PredictionResult

logger = logging.getLogger("StrokeAPI")


class StrokeModel:
    def __init__(self):
        self.model = joblib.load("models/modelo_xgb.pkl")
        self.scaler = joblib.load("models/scaler.pkl")
        self.preprocessor = Preprocessor()

    def predict(self, data: PatientData) -> PredictionResult:
        try:
            # Converter para DataFrame
            input_df = pd.DataFrame([data.dict()])
            logger.debug(f"Raw input data: {input_df.to_dict(orient='records')}")

            # Pré-processamento para obter as colunas corretas
            processed_data = self.preprocessor.transform(input_df)
            logger.debug(f"Processed columns: {processed_data.columns.tolist()}")

            # IMPORTANTE: Aplicar o scaler em TODAS as features
            # Precisamos usar o escaler exatamente como ele foi treinado
            scaled_data = self.scaler.transform(processed_data)

            # Converter de volta para DataFrame
            scaled_df = pd.DataFrame(scaled_data, columns=processed_data.columns)

            # Fazer a predição
            predicted_proba = self.model.predict_proba(scaled_df)
            logger.debug(f"Prediction probabilities: {predicted_proba}")

            probability = predicted_proba[0][1]  # Probabilidade da classe positiva (1)
            prediction = 1 if probability >= 0.5 else 0

            result = PredictionResult(
                probability=float(probability),
                prediction=int(prediction),
                risk_category="Alto risco" if prediction == 1 else "Baixo risco",
            )

            logger.debug(f"Prediction result: {result}")
            return result

        except Exception as e:
            logger.error(f"Prediction error: {str(e)}", exc_info=True)
            raise self._handle_error(str(e))

    def _handle_error(self, error_msg: str):
        return Exception(f"Model error: {error_msg}")
