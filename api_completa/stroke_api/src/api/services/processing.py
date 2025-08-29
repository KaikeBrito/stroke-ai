# api/processing.py

import pandas as pd
from schemas.schemas import PatientData

def preprocess_data(data: PatientData, assets: object) -> pd.DataFrame:
    """
    Executa todo o pipeline de pré-processamento nos dados de entrada.
    """
    if not all([assets.imputer, assets.scaler, assets.encoder, assets.features_expected]):
        raise RuntimeError("Pré-processadores ou lista de features não foram carregados corretamente.")

    df = pd.DataFrame([data.model_dump()])

    numeric_impute_cols = ["age", "avg_glucose_level", "bmi"]
    if df["bmi"].isnull().any():
        df[numeric_impute_cols] = assets.imputer.transform(df[numeric_impute_cols])

    df["ever_married"] = df["ever_married"].map({"No": 0, "Yes": 1})
    df["residence_type"] = df["residence_type"].map({"Rural": 0, "Urban": 1})

    categorical_cols = ["gender", "work_type", "smoking_status"]
    encoder = assets.encoder
    encoded_data = encoder.transform(df[categorical_cols])
    encoded_cols = encoder.get_feature_names_out(categorical_cols)
    encoded_df = pd.DataFrame(encoded_data, columns=encoded_cols, index=df.index)

    numeric_cols = ["age", "hypertension", "heart_disease", "ever_married",
                    "residence_type", "avg_glucose_level", "bmi"]
    final_df = pd.concat([df[numeric_cols], encoded_df], axis=1)

    scaler_cols = ["age", "avg_glucose_level", "bmi"]
    final_df[scaler_cols] = assets.scaler.transform(final_df[scaler_cols])

    for feature in assets.features_expected:
        if feature not in final_df.columns:
            final_df[feature] = 0

    final_df = final_df[assets.features_expected]

    return final_df

def process_shap_values(shap_values, preprocessed_df, num_factors=3):
    """
    Processa os valores SHAP brutos para extrair os fatores de maior impacto.
    
    Args:
        shap_values (np.array): O array de valores SHAP para a predição.
        preprocessed_df (pd.DataFrame): O DataFrame com os dados do paciente após o pré-processamento.
        num_factors (int): O número de fatores mais importantes a serem retornados.

    Returns:
        dict: Um dicionário com os fatores de risco positivos e negativos.
    """
    feature_names = preprocessed_df.columns
    feature_impacts = list(zip(feature_names, shap_values))

    positive_factors = [item for item in feature_impacts if item[1] > 0]
    negative_factors = [item for item in feature_impacts if item[1] < 0]

    positive_factors.sort(key=lambda x: x[1], reverse=True)
    negative_factors.sort(key=lambda x: x[1], reverse=False)

    formatted_positive = [
        {"feature": feature, "impact": float(round(impact, 4))}
        for feature, impact in positive_factors[:num_factors]
    ]
    formatted_negative = [
        {"feature": feature, "impact": float(round(impact, 4))}
        for feature, impact in negative_factors[:num_factors]
    ]

    return {
        "positive_contributors": formatted_positive,
        "negative_contributors": formatted_negative
    }