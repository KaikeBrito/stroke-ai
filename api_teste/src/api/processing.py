# api/processing.py

import pandas as pd
from api.schemas import PatientData

def preprocess_data(data: PatientData, assets: object) -> pd.DataFrame:
    """
    Executa todo o pipeline de pré-processamento nos dados de entrada.
    """
    if not all([assets.imputer, assets.scaler, assets.encoder, assets.features_expected]):
        raise RuntimeError("Pré-processadores ou lista de features não foram carregados corretamente.")

    # Usa model_dump() em vez do obsoleto .dict()
    df = pd.DataFrame([data.model_dump()])

    numeric_impute_cols = ["age", "avg_glucose_level", "bmi"]
    if df["bmi"].isnull().any():
        df[numeric_impute_cols] = assets.imputer.transform(df[numeric_impute_cols])

    df["ever_married"] = df["ever_married"].map({"No": 0, "Yes": 1})
    df["Residence_type"] = df["Residence_type"].map({"Rural": 0, "Urban": 1})

    categorical_cols = ["gender", "work_type", "smoking_status"]
    encoder = assets.encoder
    encoded_data = encoder.transform(df[categorical_cols])
    encoded_cols = encoder.get_feature_names_out(categorical_cols)
    encoded_df = pd.DataFrame(encoded_data, columns=encoded_cols, index=df.index)

    numeric_cols = ["age", "hypertension", "heart_disease", "ever_married",
                    "Residence_type", "avg_glucose_level", "bmi"]
    final_df = pd.concat([df[numeric_cols], encoded_df], axis=1)

    scaler_cols = ["age", "avg_glucose_level", "bmi"]
    final_df[scaler_cols] = assets.scaler.transform(final_df[scaler_cols])

    for feature in assets.features_expected:
        if feature not in final_df.columns:
            final_df[feature] = 0

    final_df = final_df[assets.features_expected]

    return final_df
