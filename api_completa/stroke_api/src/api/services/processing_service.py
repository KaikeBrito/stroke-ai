# api/processing.py
import numpy as np
import pandas as pd
from typing import Any, List
import re

# -----------------------
# Normalization helpers
# -----------------------
def _normalize_str(v: Any) -> str:
    if pd.isna(v):
        return ""
    return str(v).strip()

def _norm_for_matching(s: str) -> str:
    """
    Normalização usada para matching:
    - lowercase
    - replace non-alnum by space
    - collapse spaces
    - trim
    Ex.: "Ex-fumante" -> "ex fumante"
    """
    if s is None:
        return ""
    s = str(s).strip().lower()
    s = re.sub(r'[^0-9a-z]+', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def _normalize_for_key(s: str) -> str:
    """Normalization used for key-matching with features_expected (underscore style)."""
    if s is None:
        return ""
    s = str(s).strip().lower()
    s = re.sub(r'[^0-9a-z]+', '_', s)
    s = re.sub(r'_+', '_', s).strip('_')
    return s

# -----------------------
# PT -> canonical maps (raw)
# -----------------------
_GENDER_PT_MAP_RAW = {
    "feminino": "female",
    "masculino": "male",
    "outro": "other",
    "não": "other",
    "nao": "other"
}

_WORKTYPE_PT_MAP_RAW = {
    "setor privado": "private",
    "privado": "private",
    "autônomo": "self-employed",
    "autonomo": "self-employed",
    "funcionário público": "govt_job",
    "funcionario publico": "govt_job",
    "criança": "children",
    "crianca": "children",
    "nunca trabalhou": "never_worked",
    "never worked": "never_worked"
}


_SMOKING_PT_MAP_RAW = {
    "nunca fumou": "never smoked",
    "Nunca fumou": "never smoked",
    "ex-fumante": "formerly smoked",
    "Ex-fumante": "formerly smoked",
    "fumante": "smokes",
    "Fumante": "smokes",
    "desconhecido": "unknown",
    "Desconhecido": "unknown",
    "unknown": "unknown"
}

# Build normalized-keys versions of the PT maps for robust lookup
_GENDER_PT_MAP = { _norm_for_matching(k): v for k, v in _GENDER_PT_MAP_RAW.items() }
_WORKTYPE_PT_MAP = { _norm_for_matching(k): v for k, v in _WORKTYPE_PT_MAP_RAW.items() }
_SMOKING_PT_MAP = { _norm_for_matching(k): v for k, v in _SMOKING_PT_MAP_RAW.items() }

# -----------------------
# Matching helpers
# -----------------------
def _build_training_norm_map(training_categories: List[str]) -> dict:
    """
    Return mapping from normalized training-category -> original training category.
    """
    m = {}
    for cat in training_categories:
        norm = _norm_for_matching(cat)
        m[norm] = cat
    return m

def _find_direct_match(v_raw: str, training_categories: List[str]) -> str | None:
    """Try to find an exact or case-insensitive match."""
    v_raw_lower = v_raw.lower()
    exact_match = None
    case_insensitive_match = None
    for cat in training_categories:
        if cat == v_raw:
            exact_match = cat
            break
        if cat.lower() == v_raw_lower:
            case_insensitive_match = cat
    return exact_match or case_insensitive_match

def _find_pt_mapped_match(norm: str, pt_map_norm: dict, training_norm_map: dict, training_categories: List[str]) -> str | None:
    """Try to find a match through the Portuguese mapping."""
    if not pt_map_norm:
        return None

    mapped = pt_map_norm.get(norm)
    if not mapped:
        return None

    # Try to match the canonical value (e.g., "formerly smoked") via its normalized form
    mapped_norm = _norm_for_matching(mapped)
    if mapped_norm in training_norm_map:
        return training_norm_map[mapped_norm]

    # Fallback: check if the canonical string itself is a training category
    if mapped in training_categories:
        return mapped

    return None

def _map_to_training_category(value: Any, training_categories: List[str], pt_map_norm: dict = None) -> Any:
    """
    Map input value (possibly PT/varied) to the exact training category string if possible.
    """
    v_raw = _normalize_str(value)
    if not v_raw:
        return value

    # 1 & 2: Exact and case-insensitive match
    if match := _find_direct_match(v_raw, training_categories):
        return match

    # Build maps for normalized matching
    norm = _norm_for_matching(v_raw)
    training_norm_map = _build_training_norm_map(training_categories)

    # 3: Normalized match to training categories
    if norm in training_norm_map:
        return training_norm_map[norm]

    # 4: Try PT map (normalized keys) -> canonical -> training category
    if match := _find_pt_mapped_match(norm, pt_map_norm, training_norm_map, training_categories):
        return match

    # 5: Fallback to original value
    return value

# -----------------------
# Steps (small functions)
# -----------------------
def _validate_assets(assets: Any):
    if not all([getattr(assets, "imputer", None), getattr(assets, "scaler", None),
                getattr(assets, "encoder", None), getattr(assets, "features_expected", None)]):
        raise RuntimeError("Pré-processadores ou lista de features não foram carregados corretamente.")

def _to_raw_dict(data: Any) -> dict:
    if hasattr(data, "model_dump"):
        return data.model_dump()
    if hasattr(data, "dict"):
        return data.dict()
    if isinstance(data, dict):
        return data
    return getattr(data, "__dict__", {})

def _numeric_impute_if_needed(df: pd.DataFrame, assets: Any):
    numeric_impute_cols = [c for c in ["age", "avg_glucose_level", "bmi"] if c in df.columns]
    if numeric_impute_cols and df[numeric_impute_cols].isnull().any(axis=None):
        df[numeric_impute_cols] = assets.imputer.transform(df[numeric_impute_cols])
    return df

def _map_simple_fields(df: pd.DataFrame):
    if "ever_married" in df.columns:
        df["ever_married"] = df["ever_married"].astype(str).str.strip().str.lower().map({
            "yes": 1, "sim": 1, "s": 1, "true": 1, "1": 1,
            "no": 0, "não": 0, "nao": 0, "n": 0, "false": 0, "0": 0
        }).fillna(df["ever_married"]).astype(float)

    if "residence_type" in df.columns:
        df["residence_type"] = df["residence_type"].astype(str).str.strip().str.lower().map({
            "rural": 0, "urbano": 1, "urban": 1, "urban area": 1
        }).fillna(df["residence_type"])
    return df

def _encode_categorical(df: pd.DataFrame, assets: Any) -> pd.DataFrame:
    categorical_cols = [c for c in ["gender", "work_type", "smoking_status"] if c in df.columns]
    if not categorical_cols:
        return pd.DataFrame(index=df.index)

    encoder = assets.encoder
    for i, col in enumerate(categorical_cols):
        try:
            training_cats = list(encoder.categories_[i])
        except Exception:
            training_cats = []

        pt_map_norm = None
        if col == "gender":
            pt_map_norm = _GENDER_PT_MAP
        elif col == "work_type":
            pt_map_norm = _WORKTYPE_PT_MAP
        elif col == "smoking_status":
            pt_map_norm = _SMOKING_PT_MAP

        # apply mapping per cell using the normalized maps + training categories
        df[col] = df[col].apply(lambda v, cats=training_cats, pm=pt_map_norm: _map_to_training_category(v, cats, pm))

    # Get encoder output column names AS-IS (these reflect training)
    encoded_arr = encoder.transform(df[categorical_cols])
    encoded_cols = list(encoder.get_feature_names_out(categorical_cols))
    encoded_df = pd.DataFrame(encoded_arr, columns=encoded_cols, index=df.index)
    return encoded_df

def _build_final_df(df: pd.DataFrame, encoded_df: pd.DataFrame, assets: Any) -> pd.DataFrame:
    numeric_cols = [c for c in ["age", "hypertension", "heart_disease", "ever_married",
                                "residence_type", "avg_glucose_level", "bmi"] if c in df.columns]
    final_df = pd.concat([df[numeric_cols], encoded_df], axis=1)

    scaler_cols = [c for c in ["age", "avg_glucose_level", "bmi"] if c in final_df.columns]
    if scaler_cols:
        final_df[scaler_cols] = assets.scaler.transform(final_df[scaler_cols])

    # map normalized name -> expected original training name
    features_expected = list(assets.features_expected)
    features_map = { _normalize_for_key(f): f for f in features_expected }

    # rename columns in final_df to match exactly the expected training names when possible
    rename_dict = {}
    for col in final_df.columns:
        norm = _normalize_for_key(col)
        if norm in features_map:
            target = features_map[norm]
            if col != target:
                rename_dict[col] = target
    if rename_dict:
        final_df = final_df.rename(columns=rename_dict)

    # ensure all expected features exist
    for f in features_expected:
        if f not in final_df.columns:
            final_df[f] = 0.0

    final_df = final_df[features_expected].astype(float)
    return final_df

# -----------------------
# Public API
# -----------------------
def preprocess_data(data: Any, assets: Any) -> pd.DataFrame:
    """
    Preprocessa os dados do paciente ajustando mapeamentos PT/EN, aplicando imputer,
    encoder e scaler, e alinhando as colunas exatamente com assets.features_expected.
    """
    _validate_assets(assets)
    raw = _to_raw_dict(data)
    df = pd.DataFrame([raw])

    df = _numeric_impute_if_needed(df, assets)
    df = _map_simple_fields(df)
    encoded_df = _encode_categorical(df, assets)
    final_df = _build_final_df(df, encoded_df, assets)

    return final_df

# -----------------------
# SHAP processing helpers
# -----------------------
def _get_group_prefixes(cols: List[str]) -> set:
    prefix_counts = {}
    for c in cols:
        if "_" in c:
            prefix = c.split("_")[0]
            prefix_counts[prefix] = prefix_counts.get(prefix, 0) + 1
    return {p for p, cnt in prefix_counts.items() if cnt > 1}

def _handle_categorical_groups(cols: List[str], arr: np.ndarray, row: pd.Series, group_prefixes: set) -> tuple:
    used_cols = set()
    contributors = []
    for prefix in group_prefixes:
        group_cols = [c for c in cols if c.startswith(prefix + "_")]
        active_col = None
        for c in group_cols:
            try:
                if np.isclose(float(row[c]), 1.0):
                    active_col = c
                    break
            except Exception:
                continue
        if active_col is None:
            idxs = [cols.index(c) for c in group_cols]
            group_shaps = [(c, arr[i]) for c, i in zip(group_cols, idxs)]
            active_col, _ = max(group_shaps, key=lambda x: abs(x[1]))
        idx = cols.index(active_col)
        impact = float(arr[idx])
        contributors.append((active_col, impact))
        used_cols.update(group_cols)
    return contributors, used_cols

def _handle_remaining_features(cols: List[str], arr: np.ndarray, used_cols: set) -> list:
    contributors = []
    for i, c in enumerate(cols):
        if c not in used_cols:
            impact = float(arr[i])
            contributors.append((c, impact))
    return contributors

def process_shap_values(shap_values: Any, preprocessed_df: pd.DataFrame, num_factors: int = 3):
    """
    Agrupa colunas one-hot por variável categórica e retorna os principais
    fatores positivos e negativos. Para cada grupo categórico, exibe apenas
    a categoria ativa (se houver) ou a categoria de maior |SHAP| como fallback.
    """
    arr = np.ravel(shap_values)
    cols = list(preprocessed_df.columns)

    if arr.shape[0] != len(cols):
        raise ValueError("Dimensão de shap_values incompatível com preprocessed_df")

    row = preprocessed_df.iloc[0]

    group_prefixes = _get_group_prefixes(cols)
    group_contributors, used_cols = _handle_categorical_groups(cols, arr, row, group_prefixes)
    remaining_contributors = _handle_remaining_features(cols, arr, used_cols)
    contributors = group_contributors + remaining_contributors

    positive = sorted([(f, i) for f, i in contributors if i > 0], key=lambda x: x[1], reverse=True)
    negative = sorted([(f, i) for f, i in contributors if i < 0], key=lambda x: x[1])

    formatted_positive = [{"feature": feat, "impact": float(round(imp, 6))} for feat, imp in positive[:num_factors]]
    formatted_negative = [{"feature": feat, "impact": float(round(imp, 6))} for feat, imp in negative[:num_factors]]

    return {"positive_contributors": formatted_positive, "negative_contributors": formatted_negative}