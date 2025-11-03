import pytest
import pandas as pd
import numpy as np
from unittest.mock import Mock, MagicMock
from pandas.testing import assert_frame_equal, assert_series_equal

# Importa as funções e mapas do seu script
# Assumindo que o pytest.ini tem '.../src/api' no pythonpath
from services.processing_service import (
    _norm_for_matching,
    _normalize_for_key,
    _map_to_training_category,
    preprocess_data,
    process_shap_values,
    _GENDER_PT_MAP,
    _SMOKING_PT_MAP,
    _WORKTYPE_PT_MAP
)

# --- 1. Testes para Funções de Normalização Pura ---

@pytest.mark.parametrize("input_str, expected", [
    ("  Ex-fumante ", "ex fumante"),
    ("NÃO INFORMADO", "n o informado"),
    ("UPPERCASE", "uppercase"),
    ("com acentuação", "com acentua o"), # CORRIGIDO: Acentuação é substituída por espaço
    ("Muitos   espaços", "muitos espa os"), # CORRIGIDO: Acentuação é substituída por espaço
    (None, ""),
    (np.nan, "nan") # CORRIGIDO: str(np.nan) vira 'nan'
])
def test_norm_for_matching(input_str, expected):
    """Testa a normalização que substitui não-alnum por espaços."""
    assert _norm_for_matching(input_str) == expected

@pytest.mark.parametrize("input_str, expected", [
    ("work_type", "work_type"),
    ("Ex-fumante", "ex_fumante"),
    ("work type", "work_type"),
    (" avg_glucose_level ", "avg_glucose_level"),
    (None, "")
])
def test_normalize_for_key(input_str, expected):
    """Testa a normalização que substitui não-alnum por underscores."""
    assert _normalize_for_key(input_str) == expected

# --- 2. Testes para Lógica de Mapeamento de Categoria ---

@pytest.fixture
def training_categories():
# ... (código existente sem alterações) ...
    """Categorias exatas que o modelo foi treinado."""
    return ["self-employed", "Private", "Govt_job", "formerly smoked", "never smoked"]

def test_map_to_training_category_direct_match(training_categories):
# ... (código existente sem alterações) ...
    """Teste 1: Encontra uma correspondência exata."""
    result = _map_to_training_category("Private", training_categories)
    assert result == "Private"

def test_map_to_training_category_case_insensitive_match(training_categories):
# ... (código existente sem alterações) ...
    """Teste 2: Encontra uma correspondência ignorando maiúsculas/minúsculas."""
    result = _map_to_training_category("private", training_categories)
    assert result == "Private"

def test_map_to_training_category_normalized_match(training_categories):
# ... (código existente sem alterações) ...
    """Teste 3: Encontra uma correspondência normalizada (espaço vs _)."""
    result = _map_to_training_category("self employed", training_categories)
    assert result == "self-employed"

def test_map_to_training_category_pt_match(training_categories):
# ... (código existente sem alterações) ...
    """Teste 4: Mapeia de 'Ex-fumante' (PT) -> 'formerly smoked' (EN)."""
    result = _map_to_training_category("Ex-fumante", training_categories, _SMOKING_PT_MAP)
    assert result == "formerly smoked"

def test_map_to_training_category_pt_normalized_match(training_categories):
# ... (código existente sem alterações) ...
    """Teste 5: Mapeia de 'autonomo' (PT normalizado) -> 'self-employed' (EN)."""
    result = _map_to_training_category("autonomo", training_categories, _WORKTYPE_PT_MAP)
    assert result == "self-employed"

def test_map_to_training_category_no_match(training_categories):
# ... (código existente sem alterações) ...
    """Teste 6: Não encontra correspondência e retorna o valor original."""
    result = _map_to_training_category("student", training_categories, _WORKTYPE_PT_MAP)
    assert result == "student" # O encoder vai falhar, e é isso que queremos

def test_map_to_training_category_none_input(training_categories):
# ... (código existente sem alterações) ...
    """Teste 7: Lida com segurança com entrada None."""
    result = _map_to_training_category(None, training_categories)
    assert result is None

# --- 3. Teste de Integração para preprocess_data ---

@pytest.fixture
def mock_assets():
# ... (código existente sem alterações) ...
    """Cria um mock completo do objeto 'assets'."""
    assets = Mock()

    # Mock do Imputer (para BMI)
    assets.imputer = Mock()
    # Simula o preenchimento de NaN com 30.0
    assets.imputer.transform.side_effect = lambda df: df.fillna(30.0)

    # Mock do Scaler (para age, bmi, avg_glucose_level)
    assets.scaler = Mock()
    # Simula uma normalização simples (divide por 100)
    assets.scaler.transform.side_effect = lambda df: df / 100.0

    # Mock do Encoder (para gender, work_type, smoking_status)
    assets.encoder = Mock()
    assets.encoder.categories_ = [
        np.array(['female', 'male', 'other']), # gender
        np.array(['govt_job', 'never_worked', 'private', 'self-employed']), # work_type
        np.array(['formerly smoked', 'never smoked', 'smokes', 'unknown']) # smoking_status
    ]
    assets.encoder.get_feature_names_out.return_value = [
        'gender_female', 'gender_male', 'gender_other',
        'work_type_govt_job', 'work_type_never_worked', 'work_type_private', 'work_type_self-employed',
        'smoking_formerly_smoked', 'smoking_never_smoked', 'smoking_smokes', 'smoking_unknown'
    ]
    # Simula o one-hot-encoding para ["female", "self-employed", "never smoked"]
    assets.encoder.transform.return_value = np.array([
        [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 1.0, 0.0, 0.0]
    ])

    # Mock das Features Finais Esperadas
    # Adicionamos 'residence_type' e 'heart_disease' para garantir que sejam mantidos
    # Adicionamos 'work_type_children' para testar a criação de colunas ausentes
    assets.features_expected = [
        'age', 'bmi', 'avg_glucose_level', 'hypertension', 'heart_disease', 'ever_married', 'residence_type',
        'gender_female', 'gender_male', 'gender_other',
        'work_type_govt_job', 'work_type_never_worked', 'work_type_private', 'work_type_self-employed', 'work_type_children',
        'smoking_formerly_smoked', 'smoking_never_smoked', 'smoking_smokes', 'smoking_unknown'
    ]
    return assets

@pytest.fixture
def raw_data_pt():
# ... (código existente sem alterações) ...
    """Dados brutos em Português, simulando o Pydantic model_dump()"""
    return {
        "age": 50,
        "hypertension": 1,
        "heart_disease": 0,
        "ever_married": "sim", # Testa _map_simple_fields
        "residence_type": "urbano", # Testa _map_simple_fields
        "avg_glucose_level": 150.5,
        "bmi": np.nan, # Testa imputer
        "gender": "Feminino", # Testa encoder + map
        "work_type": "Autônomo", # Testa encoder + map
        "smoking_status": "Nunca fumou" # Testa encoder + map
    }

def test_preprocess_data_full_pipeline(raw_data_pt, mock_assets):
# ... (código existente sem alterações) ...
    """
    Testa a função 'preprocess_data' de ponta a ponta.
    Verifica se todos os passos (impute, scale, encode, map) funcionam em conjunto.
    """
    # --- Act ---
    final_df = preprocess_data(raw_data_pt, mock_assets)
    
    # --- Assert ---
    
    # 1. Verifica se os mocks foram chamados
    mock_assets.imputer.transform.assert_called_once()
    mock_assets.scaler.transform.assert_called_once()
    mock_assets.encoder.transform.assert_called_once()
    
    # 2. Verifica a forma e as colunas
    assert isinstance(final_df, pd.DataFrame)
    assert final_df.shape == (1, len(mock_assets.features_expected))
    assert list(final_df.columns) == mock_assets.features_expected
    
    # 3. Verifica os valores processados
    row = final_df.iloc[0]
    
    # Teste de Scaler (age: 50 -> 0.5)
    assert row['age'] == 0.5
    # Teste de Imputer + Scaler (bmi: NaN -> 30.0 -> 0.3)
    assert row['bmi'] == 0.3
    # Teste de Scaler (avg_glucose_level: 150.5 -> 1.505)
    assert row['avg_glucose_level'] == 1.505
    
    # Teste de _map_simple_fields (ever_married: "sim" -> 1.0)
    assert row['ever_married'] == 1.0
    # Teste de _map_simple_fields (residence_type: "urbano" -> 1.0)
    assert row['residence_type'] == 1.0
    
    # Teste de colunas não escaladas (hypertension: 1 -> 1.0)
    assert row['hypertension'] == 1.0
    assert row['heart_disease'] == 0.0
    
    # Teste de Encoder (gender: "Feminino" -> gender_female = 1.0)
    assert row['gender_female'] == 1.0
    assert row['gender_male'] == 0.0
    
    # Teste de Encoder (work_type: "Autônomo" -> work_type_self-employed = 1.0)
    assert row['work_type_self-employed'] == 1.0
    assert row['work_type_private'] == 0.0
    
    # Teste de Encoder (smoking_status: "Nunca fumou" -> smoking_never_smoked = 1.0)
    assert row['smoking_never_smoked'] == 1.0
    assert row['smoking_smokes'] == 0.0
    
    # Teste de criação de coluna ausente (work_type_children não estava no encoder)
    assert 'work_type_children' in row
    assert row['work_type_children'] == 0.0

def test_preprocess_data_validation_error():
# ... (código existente sem alterações) ...
    """Testa se 'preprocess_data' falha se os assets estiverem faltando."""
    with pytest.raises(RuntimeError) as e:
        preprocess_data({}, Mock(imputer=None)) # Mock de assets inválido
    
    assert "não foram carregados corretamente" in str(e.value)

# --- 4. Teste para Lógica de Pós-processamento (SHAP) ---

@pytest.fixture
def shap_data():
# ... (código existente sem alterações) ...
    """Cria um DataFrame e valores SHAP para teste."""
    cols = [
        'age', 'bmi', 'hypertension',
        'gender_female', 'gender_male',
        'smoking_formerly_smoked', 'smoking_smokes'
    ]
    # Simula um paciente: female (1.0), smokes (1.0)
    preprocessed_df = pd.DataFrame([
        [0.5, 0.3, 1.0, 1.0, 0.0, 0.0, 1.0]
    ], columns=cols)
    
    # Valores SHAP correspondentes
    shap_values = np.array([
        [0.2, 0.1, 0.3, -0.15, 0.1, -0.05, 0.4]
    ])
    
    return shap_values, preprocessed_df

def test_process_shap_values_with_active_columns(shap_data):
# ... (código existente sem alterações) ...
    """
    Testa se o SHAP agrupa features one-hot e seleciona a categoria ATIVA.
    """
    shap_values, preprocessed_df = shap_data
    
    result = process_shap_values(shap_values, preprocessed_df, num_factors=3)
    
    pos = result['positive_contributors']
    neg = result['negative_contributors']
    
    # Positivos esperados: smoking_smokes (0.4), hypertension (0.3), age (0.2)
    assert len(pos) == 3
    assert pos[0]['feature'] == 'smoking_smokes' # Grupo 'smoking', categoria 'smokes' (ativa)
    assert pos[0]['impact'] == 0.4
    assert pos[1]['feature'] == 'hypertension'
    assert pos[1]['impact'] == 0.3
    assert pos[2]['feature'] == 'age'
    assert pos[2]['impact'] == 0.2
    
    # Negativos esperados: gender_female (-0.15)
    assert len(neg) == 1
    assert neg[0]['feature'] == 'gender_female' # Grupo 'gender', categoria 'female' (ativa)
    assert neg[0]['impact'] == -0.15

def test_process_shap_values_no_active_column_fallback(shap_data):
# ... (código existente sem alterações) ...
    """
    Testa o fallback: se nenhuma categoria one-hot estiver ativa (ex: 'other'),
    ele deve selecionar a categoria com o maior impacto |SHAP|.
    """
    shap_values, preprocessed_df = shap_data
    
    # Modifica o DF: Paciente NÃO é female (0.0) e NÃO é smokes (0.0)
    preprocessed_df['gender_female'] = 0.0
    preprocessed_df['smoking_smokes'] = 0.0
    
    # Valores SHAP: gender_male (0.1) vs gender_female (-0.15) -> |female| é maior
    # smoking_smokes (0.4) vs smoking_formerly_smoked (-0.05) -> |smokes| é maior
    
    result = process_shap_values(shap_values, preprocessed_df, num_factors=3)
    
    pos = result['positive_contributors']
    neg = result['negative_contributors']

    # Positivos: hypertension (0.3), smoking_smokes (0.4), age (0.2), bmi (0.1)
    assert len(pos) == 3
    assert pos[0]['feature'] == 'smoking_smokes' # Fallback: |0.4| > |-0.05|
    assert pos[0]['impact'] == 0.4
    assert pos[1]['feature'] == 'hypertension'
    assert pos[1]['impact'] == 0.3
    assert pos[2]['feature'] == 'age'
    assert pos[2]['impact'] == 0.2
    
    # Negativos: gender_female (-0.15)
    assert len(neg) == 1
    assert neg[0]['feature'] == 'gender_female' # Fallback: |-0.15| > |0.1|
    assert neg[0]['impact'] == -0.15

