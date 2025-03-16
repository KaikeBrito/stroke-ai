# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler, PowerTransformer
from imblearn.under_sampling import RandomUnderSampler, TomekLinks
from imblearn.over_sampling import SMOTE
from imblearn.under_sampling import RandomUnderSampler



# %%
# 📌 1️⃣ Carregar os dados
df = pd.read_csv("dados/stroke_prediction_dataset.csv")

# 📌 2️⃣ Remover colunas irrelevantes
df.drop(columns=["Patient ID", "Patient Name"], inplace=True)

# %%
def extract_unique_symptoms(df, symptoms_column="Symptoms"):
    # Verifica se a coluna existe no DataFrame
    if symptoms_column not in df.columns:
        raise ValueError(f"A coluna '{symptoms_column}' não foi encontrada no DataFrame.")
    
    # Inicializa um conjunto para armazenar sintomas únicos
    unique_symptoms = set()
    
    # Itera sobre cada valor na coluna de sintomas
    for symptom_str in df[symptoms_column]:
        # Verifica se o valor não é NaN
        if pd.notna(symptom_str):
            # Divide a string por vírgulas e normaliza cada sintoma
            symptoms = [s.strip().lower() for s in str(symptom_str).split(',')]
            # Adiciona os sintomas ao conjunto de sintomas únicos
            unique_symptoms.update(symptoms)
    
    # Remove entradas vazias (caso existam)
    unique_symptoms.discard('')
    
    # Retorna a lista de sintomas únicos
    return list(unique_symptoms)

# %%
unique_symptoms = extract_unique_symptoms(df, symptoms_column="Symptoms")
print(unique_symptoms)

# %%
# Passo 1: Preencher valores vazios com "no-symptoms"
df['Symptoms'] = df['Symptoms'].fillna('no-symptoms')

# Passo 2: Padronizar "no symptoms" para "no-symptoms" (com hífen)
df['Symptoms'] = df['Symptoms'].str.replace('no symptoms', 'no-symptoms')

# Passo 3: Dividir sintomas em listas (ex: "weakness, headache" → ["weakness", "headache"])
df['Symptoms'] = df['Symptoms'].apply(lambda x: [s.strip() for s in x.split(',')])

# Passo 4: Criar colunas binárias para cada sintoma


# Inicializar o codificador
mlb = MultiLabelBinarizer()

# Ajustar e transformar a coluna "Symptoms"
symptoms_encoded = pd.DataFrame(
    mlb.fit_transform(df['Symptoms']),
    columns=['symptom_' + symptom for symptom in mlb.classes_],
    index=df.index
)

# Passo 5: Substituir "no-symptoms" por 0 em todas as colunas de sintomas
# Se uma linha contém "no-symptoms", todas as colunas de sintomas serão 0
for col in symptoms_encoded.columns:
    symptoms_encoded.loc[df['Symptoms'].apply(lambda x: 'no-symptoms' in x), col] = 0

# Concatenar as novas colunas ao dataframe original
df = pd.concat([df, symptoms_encoded], axis=1)

# Remover a coluna original "Symptoms" (opcional)
df.drop('Symptoms', axis=1, inplace=True)

# Visualizar o resultado
(df.head())

# %%
# Variáveis binárias (mantenha como está)
df["Gender"] = df["Gender"].map({"Male": 1, "Female": 0})
df["Family History of Stroke"] = df["Family History of Stroke"].map({"Yes": 1, "No": 0})
df["Diagnosis"] = df["Diagnosis"].map({"Stroke": 1, "No Stroke": 0})
df["Residence Type"] = df["Residence Type"].map({"Rural": 0, "Urban": 1})


# Variáveis nominais (substitua por one-hot encoding)
nominal_cols = ["Marital Status", "Work Type", "Dietary Habits", "Physical Activity", "Alcohol Intake", "Smoking Status"]
df = pd.get_dummies(df, columns=nominal_cols, drop_first=True, dtype=int) # Evita multicolinearidade

# Exibir o DataFrame atualizado
(df.head())

# %%
# Passo 1: Verificar se todas as entradas são válidas antes de dividir
print("Valores únicos em Blood Pressure Levels:", df["Blood Pressure Levels"].unique())

# Passo 2: Tratar possíveis erros na divisão
# Exemplo: usar regex para extrair apenas números no formato "X/Y"
bp_split = df["Blood Pressure Levels"].str.extract(r'(\d+)\s*/\s*(\d+)').astype(float)
df[["Systolic BP", "Diastolic BP"]] = bp_split

# Passo 3: Verificar linhas com valores nulos após a divisão
print("Linhas com BP inválido:\n", df[bp_split.isnull().any(axis=1)])

# Passo 4 (opcional): Criar uma feature adicional (ex: pressão de pulso)
df["Pulse Pressure"] = df["Systolic BP"] - df["Diastolic BP"]

# %%
# Adicione "Stress Levels" à lista de variáveis numéricas
numeric_cols = ["Age", "Average Glucose Level", "Body Mass Index (BMI)", "Stress Levels"]

# Verifique a distribuição de "Stress Levels" (assimetria/outliers)
plt.figure(figsize=(5, 3))
sns.histplot(df["Stress Levels"], kde=True)
plt.title("Distribuição de variáveis numéricas")
plt.show()

# Escolha o scaler com base na distribuição (ex: RobustScaler se houver outliers)
scaler = RobustScaler()  # ou StandardScaler/PowerTransformer
df[numeric_cols] = scaler.fit_transform(df[numeric_cols])

# Verifique os valores atualizados
(df[numeric_cols].head())

# %%
# Extrair todos os componentes possíveis usando regex
df["HDL"] = df["Cholesterol Levels"].str.extract(r'(HDL|hdl)[:\s=]+(\d+)', expand=False)[1].astype(float)
df["LDL"] = df["Cholesterol Levels"].str.extract(r'(LDL|ldl)[:\s=]+(\d+)', expand=False)[1].astype(float)
df["Castelli Index"] = df["LDL"] / df["HDL"]

# Verificar dados faltantes
print("Valores nulos em HDL:", df["HDL"].isnull().sum())
print("Valores nulos em LDL:", df["LDL"].isnull().sum())

# Decidir como tratar valores ausentes (ex: preencher com mediana)
df["HDL"].fillna(df["HDL"].median(), inplace=True)
df["LDL"].fillna(df["LDL"].median(), inplace=True)

# Verifique os valores atualizados
(df["Castelli Index"].head())

# %%
# Lista de colunas a serem escalonadas
numeric_cols = [
    "Systolic BP", 
    "Diastolic BP", 
    "Pulse Pressure", 
    "HDL", 
    "LDL", 
    "Castelli Index"
]

# Escalonador escolhido (ex: StandardScaler)
from sklearn.preprocessing import StandardScaler

scaler = RobustScaler()
df[numeric_cols] = scaler.fit_transform(df[numeric_cols])

# %%
df[["Systolic BP", "Diastolic BP", "HDL", "LDL"]].describe()

# %%
# Remover colunas originais
df.drop(columns=["Blood Pressure Levels", "Cholesterol Levels"], inplace=True)

# %%
# Exibir o DataFrame atualizado
(df.head())

# %%
# Verificar o total de NaN por coluna
print("Valores faltantes por coluna:")
print(df.isna().sum())

# Opcional: Filtrar apenas colunas com pelo menos 1 NaN
nan_cols = df.columns[df.isna().any()].tolist()
print("\nColunas com valores faltantes:", nan_cols)

# %%
import matplotlib.pyplot as plt
import seaborn as sns

plt.figure(figsize=(10, 6))
sns.heatmap(df.isna(), cbar=False, cmap='viridis')
plt.title("Mapa de Valores Ausentes")
plt.show()

# %%
# 1. Calcular a matriz de correlação
correlation_matrix = df.corr(numeric_only=True)

# 2. Filtrar apenas as correlações com a variável alvo (Diagnosis)
target_correlation = correlation_matrix['Diagnosis'].sort_values(ascending=False)

# 3. Exibir as correlações mais relevantes
print("Correlações com a variável alvo (Diagnosis):")
print(target_correlation)

# 4. Plotar a matriz de correlação com um heatmap
plt.figure(figsize=(12, 8))
sns.heatmap(
    correlation_matrix, 
    annot=True, 
    cmap='coolwarm', 
    fmt=".2f", 
    linewidths=0.5,
    vmin=-1, 
    vmax=1
)
plt.title("Matriz de Correlação")
plt.show()

# 5. Plotar as correlações com a variável alvo em um gráfico de barras
plt.figure(figsize=(10, 6))
target_correlation.drop('Diagnosis').plot(kind='bar', color='skyblue')
plt.title("Correlação das Features com a Variável Alvo (Diagnosis)")
plt.xlabel("Features")
plt.ylabel("Correlação")
plt.axhline(y=0, color='black', linestyle='--')
plt.show()

# %%
# Calcular correlação com a variável alvo
correlation_matrix = df.corr(numeric_only=True)
target_corr = correlation_matrix['Diagnosis'].sort_values(ascending=False)

# Plotar correlações mais relevantes
plt.figure(figsize=(10, 6))
sns.heatmap(correlation_matrix[abs(correlation_matrix) > 0.1], annot=True, cmap='coolwarm')
plt.title("Correlações com a Variável Alvo (AVC)")
plt.show()

# %%
from scipy.stats import ttest_ind

# Exemplo para "Gender"
group_male = df[df['Gender'] == 1]['Diagnosis']
group_female = df[df['Gender'] == 0]['Diagnosis']
t_stat, p_value = ttest_ind(group_male, group_female)
print(f"Teste de Student para Gênero: p-value = {p_value:.4f}")

# %%
# Supondo que 'df' seja o DataFrame já processado com todas as suas transformações

# 1. Verificar as colunas finais do DataFrame
print("Colunas da nova planilha:")
print(df.columns.tolist())



# %%
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# Carregar dados
df = pd.read_csv("dados/stroke_dataset_preprocessado.csv")

# 1. Calcular correlações com a variável alvo (Diagnosis)
corr_matrix = df.corr(numeric_only=True)
target_corr = corr_matrix[['Diagnosis']].sort_values(by='Diagnosis', ascending=False)

# 2. Selecionar top 15 positivas e top 5 negativas
top_positive = target_corr.head(15)
top_negative = target_corr.tail(5)

# 3. Combinar usando pd.concat (substitui o append)
combined_corr = pd.concat([top_positive, top_negative])

# 4. Plotar
plt.figure(figsize=(10, 8))
sns.heatmap(combined_corr, annot=True, cmap='coolwarm', fmt=".2f", annot_kws={'size':10})
plt.title("Top 15 Correlações Positivas e Top 5 Negativas com Diagnóstico de AVC", pad=20)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.show()

# %%
# Colunas relevantes para as novas features
base_columns = [
    'Hypertension', 'Age', 'Average Glucose Level',
    'Body Mass Index (BMI)', 'Systolic BP', 'HDL',
    'symptom_Confusion', 'symptom_Difficulty Speaking',
    'symptom_Loss of Balance', 'symptom_Weakness', 'symptom_Blurred Vision'
]

# Preencher NaN com mediana (para numéricas) ou moda (para binárias)
for col in base_columns:
    if df[col].dtype in ['int64', 'float64']:
        df[col] = df[col].fillna(df[col].median())  # Preencher com mediana
    elif df[col].dtype == 'bool':
        df[col] = df[col].fillna(df[col].mode()[0])  # Preencher com moda

# %%
# 1. Hipertensão + Diabetes + Idade
df['Hypertension_Age_Glucose'] = (
    (df['Hypertension'] == 1).astype(int) *
    (df['Age'] > 35).astype(int) *
    (df['Average Glucose Level'] > 140).astype(int)
)


# 3. Risco Cardiovascular Total
df['Cardiovascular_Risk'] = (
    0.30 * df['Castelli Index'] +
    0.25 * df['Systolic BP'] +
    0.20 * df['Smoking Status_Formerly Smoked'] +
    0.15 * df['Physical Activity_Low'] +
    0.10 * df['Stress Levels']
)


# Score Inflamatório Proxy (sem marcadores laboratoriais)
df['Inflammatory_Proxy'] = (
    (df['Body Mass Index (BMI)'] > 28).astype(int) + 
    (df['Systolic BP'] > 130).astype(int) + 
    (df['Physical Activity_Low'] * 2) + 
    (df['Dietary Habits_Non-Vegetarian'])
)


# 4. Interação Sintomas Neurológicos x Idade
neurological_symptoms = [
    'symptom_Confusion', 
    'symptom_Difficulty Speaking', 
    'symptom_Loss of Balance', 
    'symptom_Weakness',
    'symptom_Blurred Vision'
]

# Criar um escore baseado na soma dos sintomas neurológicos
df['NeuroScore'] = df[neurological_symptoms].sum(axis=1)

# Criar um escore de fatores de risco baseando-se nas doenças e histórico clínico
df['Risk_Score'] = (
    (df['Hypertension'] == 1).astype(int) +
    (df['Heart Disease'] == 1).astype(int) +
    (df['Stroke History'] == 1).astype(int) +
    (df['Family History of Stroke'] == 1).astype(int) +
    (df['Stress Levels'] >= 2).astype(int) +  # Considerando 2 como nível moderado
    (df['Age'] >= 60).astype(int) +  # Idosos têm maior risco
    (df['Average Glucose Level'] >= 126).astype(int) +  # Diabetes (>126 mg/dL)
    (df['Body Mass Index (BMI)'] >= 30).astype(int) +  # Obesidade
    (df['Systolic BP'] >= 140).astype(int) +  # Hipertensão
    (df['LDL'] >= 160).astype(int) +  # Colesterol LDL alto
    (df['HDL'] <= 40).astype(int) +  # Colesterol HDL baixo
    (df['Smoking Status_Formerly Smoked'] == 1).astype(int) +
    (df['Smoking Status_Non-smoker'] == 0).astype(int) +  # Se ainda fuma
    (df['Alcohol Intake_Social Drinker'] == 1).astype(int) +
    (df['Alcohol Intake_Rarely'] == 1).astype(int) +
    (df['Alcohol Intake_Never'] == 0).astype(int)  # Se bebe frequentemente
)

# Criar uma nova variável para alto risco neurológico combinando os escores
df['NeuroRisk'] = df['NeuroScore'] + df['Risk_Score']

# Definir um limiar para indicar alto risco de AVC
df['High_Stroke_Risk'] = (df['NeuroRisk'] >= 5).astype(int)

# Verificar correlações (opcional)
correlation = df[['NeuroRisk', 'Diagnosis']].corr()
print(correlation)


df['Unhealthy_Lifestyle'] = (
    df['Smoking Status_Formerly Smoked'] + 
    df['Alcohol Intake_Social Drinker'] + 
    df['Physical Activity_Low']
)

df['HighRisk_Diet'] = (
    df['Dietary Habits_Non-Vegetarian'] + 
    df['Dietary Habits_Keto'] + 
    df['Dietary Habits_Paleo']
)

# Substituir as 3 features de pressão por 1 indicador integrado
df['Vascular_Health'] = (
    0.4 * df['Systolic BP'] + 
    0.3 * df['Diastolic BP'] + 
    0.2 * (df['Age']/50) * df['Pulse Pressure'] -
    0.1 * df['HDL']
)

# Função não-linear para capturar risco acumulado
df['Age_Risk_Accumulator'] = np.log1p(df['Age']) * (
    df['Hypertension'] + 
    df['Heart Disease'] + 
    (df['Average Glucose Level'] > 140)
)

df['LDL_HDL_Age'] = (df['LDL'] / df['HDL']) * (df['Age'] / 50)

# Substituir LDL/HDL por razão logarítmica
df['Log_LDL_HDL'] = np.log(df['LDL'] / df['HDL'])

df['Family_History_Hypertension'] = df['Family History of Stroke'] * df['Hypertension']

# 🔹 13. Risco Neurológico Ajustado (Prevenção de erros)
df[neurological_symptoms] = df[neurological_symptoms].fillna(0)
df['NeuroSymptom_Age_Risk'] = df[neurological_symptoms].sum(axis=1)

# 🔹 14. Correlação entre NeuroRisk e Diagnóstico de AVC
correlation = df[['NeuroRisk', 'Diagnosis']].corr()

#Verificar se as colunas existem
#missing_cols = [col for col in neurological_symptoms if col not in df.columns]
#if missing_cols:
#    print(f"Colunas ausentes: {missing_cols}")
#else:
#    print("Todas as colunas de sintomas existem.")
#
#df[neurological_symptoms] = df[neurological_symptoms].fillna(0)
#
#df['NeuroSymptom_Age_Risk'] = df[neurological_symptoms].sum(axis=1)
#
#print(df[['NeuroSymptom_Age_Risk']].head())



# %%
# 10. Risco Temporal Cumulativo
df['Cumulative_Risk'] = (
    df['Age'] * 
    (df['Hypertension_Age_Glucose'] + 
     df['Heart Disease'] * 2 + 
     df['Stroke History'] * 3)
)

# 11. Transformação de Features Existente
df['Enhanced_Castelli'] = np.where(
    df['Castelli Index'] > 4.5, 
    df['Castelli Index']**2, 
    df['Castelli Index']
)




# %%
from statsmodels.stats.outliers_influence import variance_inflation_factor

# 1. Definir a lista de NOVAS features para análise de VIF
features_vif = [
    'Unhealthy_Lifestyle',
    'HighRisk_Diet',
    'LDL_HDL_Age',
    'Family_History_Hypertension',
    'Inflammatory_Proxy',
    'NeuroRisk',
    'Log_LDL_HDL',
    'Age_Risk_Accumulator',
    'Cumulative_Risk',
    'Enhanced_Castelli'
]

# 2. Verificar se as colunas existem no DataFrame
missing_features = [col for col in features_vif if col not in df.columns]
if missing_features:
    print(f"❌ Erro: Features não encontradas: {missing_features}")
    print("Certifique-se de criar essas features antes de prosseguir.")
    exit()
else:
    print("✅ Todas as features estão presentes no DataFrame.")

# 3. Filtrar e limpar os dados
df_clean = df[features_vif].copy()

# Converter para numérico e tratar valores inválidos
df_clean = df_clean.apply(pd.to_numeric, errors='coerce')
df_clean = df_clean.replace([np.inf, -np.inf], np.nan)
df_clean = df_clean.dropna()

# 4. Verificar dados após limpeza
if df_clean.empty:
    print("❌ Erro: Nenhum dado válido após a limpeza. Verifique valores ausentes ou infinitos.")
    exit()
else:
    print(f"📊 Dados restantes após limpeza: {len(df_clean)} linhas.")

# 5. Calcular o VIF
vif_data = pd.DataFrame()
vif_data["Feature"] = features_vif
vif_data["VIF"] = [
    variance_inflation_factor(df_clean.values, i) 
    for i in range(len(features_vif))
]

print("\n📌 Resultados do VIF:")
print(vif_data.sort_values(by="VIF", ascending=False))

# %%
# Selecionar features de interesse
focus_features = [
    'Castelli Index', 
    'Systolic BP',
    'Cardiovascular_Risk', 
    'Physical Activity_Moderate', 'HDL', 'Diagnosis',
    'Unhealthy_Lifestyle',
    'HighRisk_Diet',
    'LDL_HDL_Age',
    'Family_History_Hypertension',
    'Inflammatory_Proxy',
    'NeuroRisk',
    'Log_LDL_HDL',
    'Cumulative_Risk',
    'Enhanced_Castelli'
]

plt.figure(figsize=(12, 8))
sns.heatmap(df[focus_features].corr(), annot=True, cmap="coolwarm", fmt=".2f")
plt.title("Relações entre Fatores de Risco e Diagnóstico")
plt.show()

# %%
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split

# 1. Substituir infinitos por NaN
df = df.replace([np.inf, -np.inf], np.nan)

# 2. Preencher NaN
imputer = SimpleImputer(strategy='mean')
df[df.select_dtypes(include=np.number).columns] = imputer.fit_transform(df.select_dtypes(include=np.number))

# 3. Verificar dados
print("NaN após tratamento:", df.isna().sum().sum())
print("Infinitos após tratamento:", np.isinf(df.select_dtypes(include=np.number)).sum().sum())

# 4. Aplicar SMOTE (agora sem erros)
X = df.drop(columns=["Diagnosis"])
y = df["Diagnosis"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

smote = SMOTE(random_state=42)
X_train_res, y_train_res = smote.fit_resample(X_train, y_train)

# %%
# Modelo Random Forest
from sklearn.ensemble import RandomForestClassifier


rf_model = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    class_weight="balanced",
    random_state=42
)

rf_model.fit(X_train_res, y_train_res)

# %%
# Modelo XGBoost
from xgboost import XGBClassifier


xgb_model = XGBClassifier(
    n_estimators=300,
    max_depth=5,
    learning_rate=0.05,
    scale_pos_weight=(len(y) - y.sum()) / y.sum(),  # Balanceamento
    eval_metric="auc",
    random_state=42
)

xgb_model.fit(X_train_res, y_train_res)

# %%
# Previsões
from sklearn.metrics import classification_report


y_pred_rf = rf_model.predict(X_test)
y_pred_xgb = xgb_model.predict(X_test)

# Métricas
print("📊 Relatório Random Forest:")
print(classification_report(y_test, y_pred_rf, target_names=["No AVC", "AVC"]))

print("\n📊 Relatório XGBoost:")
print(classification_report(y_test, y_pred_xgb, target_names=["No AVC", "AVC"]))

# %%
# Probabilidades para AUC-ROC
from sklearn.metrics import roc_auc_score, roc_curve


y_proba_rf = rf_model.predict_proba(X_test)[:, 1]
y_proba_xgb = xgb_model.predict_proba(X_test)[:, 1]

# Calcular AUC
auc_rf = roc_auc_score(y_test, y_proba_rf)
auc_xgb = roc_auc_score(y_test, y_proba_xgb)

# Plotar curvas ROC
plt.figure(figsize=(10, 6))
fpr_rf, tpr_rf, _ = roc_curve(y_test, y_proba_rf)
fpr_xgb, tpr_xgb, _ = roc_curve(y_test, y_proba_xgb)

plt.plot(fpr_rf, tpr_rf, label=f"Random Forest (AUC = {auc_rf:.2f})")
plt.plot(fpr_xgb, tpr_xgb, label=f"XGBoost (AUC = {auc_xgb:.2f})")
plt.plot([0, 1], [0, 1], 'k--')
plt.xlabel("Taxa de Falsos Positivos")
plt.ylabel("Taxa de Verdadeiros Positivos")
plt.title("Curva ROC")
plt.legend()
plt.show()

# %%
# Importância das features
rf_importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": rf_model.feature_importances_
}).sort_values(by="Importance", ascending=False)

# Plotar top 10
plt.figure(figsize=(12, 6))
sns.barplot(x="Importance", y="Feature", data=rf_importance.head(10))
plt.title("Importância das Features (Random Forest)")
plt.show()

# %%
# Importância das features
xgb_importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": xgb_model.feature_importances_
}).sort_values(by="Importance", ascending=False)

# Plotar top 10
plt.figure(figsize=(12, 6))
sns.barplot(x="Importance", y="Feature", data=xgb_importance.head(10))
plt.title("Importância das Features (XGBoost)")
plt.show()

# %%
numeric_cols = X.select_dtypes(include=[np.number]).columns
corr_numeric = df[numeric_cols].corrwith(df["Diagnosis"]).sort_values(ascending=False)

print("🔍 Correlações Numéricas com Diagnóstico:")
print(corr_numeric.head(20))  # Top 10 positivas
print("\n", corr_numeric.tail(5))  # Top 5 negativas

# %%
from scipy.stats import chi2_contingency

def cramers_v(x, y):
    confusion_matrix = pd.crosstab(x, y)
    chi2 = chi2_contingency(confusion_matrix)[0]
    n = confusion_matrix.sum().sum()
    phi2 = chi2 / n
    r, k = confusion_matrix.shape
    return np.sqrt(phi2 / min((k-1), (r-1)))

categorical_cols = X.select_dtypes(include=["category", "uint8"]).columns
corr_categorical = {}

for col in categorical_cols:
    corr_categorical[col] = cramers_v(df[col], df["Diagnosis"])

corr_categorical = pd.Series(corr_categorical).sort_values(ascending=False)

print("\n🔍 Correlações Categóricas com Diagnóstico (Cramér's V):")
print(corr_categorical.head(10))

# %%

import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Pré-processamento Específico para Redes Neurais
# -------------------------------------------------
# Normalização dos dados
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train_res)
X_test_scaled = scaler.transform(X_test)

# 2. Arquitetura MLP Avançada
# ---------------------------
model = Sequential([
    Dense(128, activation='relu', input_shape=(X_train_scaled.shape[1],)),
    BatchNormalization(),
    Dropout(0.3),
    Dense(64, activation='relu'),
    BatchNormalization(),
    Dropout(0.2),
    Dense(32, activation='relu'),
    Dense(1, activation='sigmoid')
])

# 3. Compilação com Otimização Adaptativa
# ---------------------------------------
optimizer = Adam(learning_rate=0.001, decay=1e-4)
model.compile(
    optimizer=optimizer,
    loss='binary_crossentropy',
    metrics=[
        tf.keras.metrics.AUC(name='auc'),
        tf.keras.metrics.Precision(name='precision'),
        tf.keras.metrics.Recall(name='recall')
    ]
)

# 4. Treinamento com Early Stopping
# ---------------------------------
early_stop = EarlyStopping(
    monitor='val_loss',
    patience=15,
    restore_best_weights=True,
    verbose=1
)

history = model.fit(
    X_train_scaled, y_train_res,
    validation_split=0.2,
    epochs=100,
    batch_size=256,
    callbacks=[early_stop],
    verbose=1
)

# 5. Avaliação Detalhada
# ----------------------
# Previsões e métricas
y_pred_proba = model.predict(X_test_scaled)
y_pred = (y_pred_proba > 0.5).astype(int)

print("\n📊 Relatório de Classificação:")
print(classification_report(y_test, y_pred, target_names=["No AVC", "AVC"]))

print(f"\nAUC-ROC: {roc_auc_score(y_test, y_pred_proba):.3f}")

# Matriz de Confusão
plt.figure(figsize=(8,6))
sns.heatmap(confusion_matrix(y_test, y_pred), 
            annot=True, fmt='d', cmap='Blues',
            xticklabels=["No AVC", "AVC"], 
            yticklabels=["No AVC", "AVC"])
plt.title("Matriz de Confusão - MLP")
plt.show()

# Curvas de Aprendizado
plt.figure(figsize=(12,5))
plt.subplot(1,2,1)
plt.plot(history.history['loss'], label='Treino')
plt.plot(history.history['val_loss'], label='Validação')
plt.title('Evolução da Loss')
plt.legend()

plt.subplot(1,2,2)
plt.plot(history.history['auc'], label='Treino')
plt.plot(history.history['val_auc'], label='Validação')
plt.title('Evolução da AUC')
plt.legend()
plt.tight_layout()
plt.show()

# 6. Interpretação do Modelo (Opcional)
# -------------------------------------
# Feature Importance via Permutation
from sklearn.inspection import permutation_importance

result = permutation_importance(model, X_test_scaled, y_test, n_repeats=10, random_state=42)

importance_df = pd.DataFrame({
    'Feature': X.columns,
    'Importance': result.importances_mean
}).sort_values('Importance', ascending=False)

plt.figure(figsize=(12,6))
sns.barplot(x='Importance', y='Feature', data=importance_df.head(15))
plt.title('Importância das Features via Permutação')
plt.show()


