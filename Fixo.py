# %%
import pandas as pd
import numpy as np
import optuna
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.ensemble import RandomForestClassifier
from imblearn.over_sampling import SMOTE
from imblearn.under_sampling import RandomUnderSampler, TomekLinks
from sklearn.feature_selection import SelectFromModel
import lightgbm as lgb
from xgboost import XGBClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import MultiLabelBinarizer



# %%
# 📌 1️⃣ Carregar os dados
df = pd.read_csv("dados/stroke_prediction_dataset.csv")

# 📌 2️⃣ Remover colunas irrelevantes
df.drop(columns=["Patient ID", "Patient Name"], inplace=True)


# %%
# Verificar se há valores vazios na coluna Symptoms
print(f"Número de valores vazios na coluna Symptoms: {df['Symptoms'].isna().sum()}")

# Preencher valores vazios com "No Symptoms"
df["Symptoms"].fillna("No Symptoms", inplace=True)

# Verificar novamente
print(f"Número de valores vazios após tratamento: {df['Symptoms'].isna().sum()}")


# %%
# Verificar a porcentagem de valores ausentes na coluna Symptoms
missing_ratio = df["Symptoms"].isna().mean()
print(f"Proporção de valores ausentes em Symptoms: {missing_ratio:.2%}")


# %%
# 1. Converter sintomas em listas, tratando vírgulas e espaços extras
df["Symptoms"] = df["Symptoms"].apply(lambda x: [s.strip().lower() for s in str(x).split(',')] if pd.notna(x) and x.strip().lower() != "no symptoms" else [])

# 2. Aplicar One-Hot Encoding
mlb = MultiLabelBinarizer()
symptoms_encoded = pd.DataFrame(mlb.fit_transform(df["Symptoms"]), columns=mlb.classes_, index=df.index)

# 3. Contar o número de sintomas por paciente
df["Total Symptoms"] = symptoms_encoded.sum(axis=1)

# 4. Criar um índice de severidade baseado no total de sintomas
df["Symptom Severity Index"] = df["Total Symptoms"] / symptoms_encoded.shape[1]

# 5. Vetorização de sintomas com TF-IDF (opcional)
vectorizer = TfidfVectorizer(max_features=20, ngram_range=(1, 3))  # Unigram, Bigram e Trigram
X_symptoms = vectorizer.fit_transform(df["Symptoms"].astype(str))

# 6. Criar um DataFrame para armazenar a vetorização TF-IDF
tfidf_features = pd.DataFrame(X_symptoms.toarray(), columns=vectorizer.get_feature_names_out(), index=df.index)

# 7. Concatenar todos os dados ao DataFrame original
df = pd.concat([df, symptoms_encoded, tfidf_features], axis=1)

# 8. Remover a coluna original de sintomas (opcional)
df.drop(columns=["Symptoms"], inplace=True)

# Exibir as primeiras linhas para ver o resultado
print(df.head())

# %%
# 📌 5️⃣ Converter colunas categóricas para números
df["Gender"] = df["Gender"].map({"Male": 1, "Female": 0})
df["Family History of Stroke"] = df["Family History of Stroke"].map({"Yes": 1, "No": 0})
df["Diagnosis"] = df["Diagnosis"].map({"Stroke": 1, "No Stroke": 0})
df["Residence Type"] = df["Residence Type"].map({"Rural": 0, "Urban": 1})


# Variáveis nominais (substitua por one-hot encoding)
nominal_cols = ["Marital Status", "Work Type", "Dietary Habits", "Physical Activity", "Alcohol Intake", "Smoking Status"]
df = pd.get_dummies(df, columns=nominal_cols, drop_first=True, dtype=int) # Evita multicolinearidade


# Exibir o DataFrame atualizado
print(df.head())


# %%
# 📌 6️⃣ Separar "Blood Pressure Levels" e "Cholesterol Levels"
df[["Systolic BP", "Diastolic BP"]] = (
    df["Blood Pressure Levels"].str.split("/", expand=True).astype(float)
)
df.drop(columns=["Blood Pressure Levels"], inplace=True)

df["HDL"] = df["Cholesterol Levels"].str.extract(r"HDL:\s*(\d+)").astype(float)
df["LDL"] = df["Cholesterol Levels"].str.extract(r"LDL:\s*(\d+)").astype(float)
df.drop(columns=["Cholesterol Levels"], inplace=True)


# %%
# 📌 7️⃣ Criar novas features derivadas
df["BP Index"] = df["Systolic BP"] / df["Diastolic BP"]
df["Cholesterol Ratio"] = df["LDL"] / df["HDL"]
df["Glucose-BMI Index"] = df["Average Glucose Level"] / df["Body Mass Index (BMI)"]


# %%
#Criar features que fazem sentido serem unidas
df["BMI-Glucose Index"] = df["Body Mass Index (BMI)"] * df["Average Glucose Level"]
df["Age-Cholesterol Ratio"] = df["Age"] * df["Cholesterol Ratio"]
df["Metabolic Risk Index"] = df["Body Mass Index (BMI)"] * df["Average Glucose Level"] * df["Cholesterol Ratio"]

# %%
df["Metabolic Risk with Age"] = df["Metabolic Risk Index"] * df["Age"]
df["BMI-Cholesterol Interaction"] = df["Body Mass Index (BMI)"] * df["Cholesterol Ratio"]
df["Age-Glucose Interaction"] = df["Age"] * df["Average Glucose Level"]
df["BP-Cholesterol Interaction"] = df["Systolic BP"] * df["Cholesterol Ratio"]
df["Stroke Risk Index"] = df["Systolic BP"] * df["Average Glucose Level"] * df["Cholesterol Ratio"] * df["Age"]
df["Stroke Risk with Age"] = df["Stroke Risk Index"] * df["Age"]
df["Stroke Risk with Glucose"] = df["Stroke Risk Index"] * df["Average Glucose Level"]
df["Cholesterol-Glucose Ratio"] = df["Cholesterol Ratio"] / df["Average Glucose Level"]
df["Age-Metabolic Risk Interaction"] = df["Age"] * df["Metabolic Risk Index"]


# %%
# Atualizar o DataFrame df_stroke com as novas features
df_stroke = df[[
    "Metabolic Risk Index",
    "BP-Cholesterol Interaction",
    "BMI-Cholesterol Interaction",
    "Stroke Risk Index",
    "Age-Glucose Interaction",
    "Age-Cholesterol Ratio",
    "Metabolic Risk with Age",
    "BMI-Glucose Index",
    "Stroke Risk with Glucose",  # Nova feature
    "Cholesterol-Glucose Ratio",  # Nova feature
    "Age-Metabolic Risk Interaction",  # Nova feature
    "Stroke Risk with Age",  # Nova feature
    "Diagnosis"
]]


# %%
# Calculando as correlações entre as colunas e verificando a mais alta
print(df_stroke.corr()["Diagnosis"].sort_values(ascending=False))


# %%
# Criar gráficos de densidade para comparar as novas features entre pessoas com e sem AVC
features = ["BMI-Cholesterol Interaction", "Stroke Risk Index", "BMI-Cholesterol Interaction","Metabolic Risk Index"]

plt.figure(figsize=(12, 8))
for i, feature in enumerate(features, 1):
    plt.subplot(2, 2, i)
    sns.kdeplot(df_stroke[df_stroke["Diagnosis"] == 0][feature], label="Sem AVC", shade=True)
    sns.kdeplot(df_stroke[df_stroke["Diagnosis"] == 1][feature], label="Com AVC", shade=True)
    plt.title(f"Distribuição de {feature}")
    plt.legend()

plt.tight_layout()
plt.show()

# %%
print("Nova planilha após pré-processamento e incorporação de Symptoms:")
print(df.head())

# %%
print(df.dtypes)

# %%
# 📌 8️⃣ Balanceamento de Classes (Aplicar SMOTE antes do UnderSampling)
X = df.drop(columns=["Diagnosis"])
y = df["Diagnosis"]

smote = SMOTE(sampling_strategy="auto", random_state=42)
X_smote, y_smote = smote.fit_resample(X, y)

under = RandomUnderSampler(sampling_strategy="auto", random_state=42)
X_resampled, y_resampled = under.fit_resample(X_smote, y_smote)


# %%
plt.figure(figsize=(12, 8))
sns.heatmap(df.corr(), annot=True, cmap="coolwarm", fmt=".2f")
plt.show()

# %%
# 📌 9️⃣ Aplicar Tomek Links para balanceamento adicional
tl = TomekLinks()
X_resampled, y_resampled = tl.fit_resample(X_resampled, y_resampled)


# %%
# 📌 🔟 Normalização dos dados
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_resampled)


# %%
# 📌 1️⃣1️⃣ Dividir em treino e teste
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y_resampled, test_size=0.2, random_state=42
)

# %%
# 📌 1️⃣2️⃣ Seleção de Features com Random Forest
selector = SelectFromModel(RandomForestClassifier(n_estimators=100, random_state=42))
selector.fit(X_train, y_train)
X_train_best = selector.transform(X_train)
X_test_best = selector.transform(X_test)


# %%
# 📌 1️⃣3️⃣ Treinamento do modelo Random Forest com Optuna
def objective_rf(trial):
    params = {
        "n_estimators": trial.suggest_int("n_estimators", 100, 500),
        "max_depth": trial.suggest_int("max_depth", 3, 15),
        "min_samples_split": trial.suggest_int("min_samples_split", 2, 10),
        "min_samples_leaf": trial.suggest_int("min_samples_leaf", 1, 5),
    }
    model = RandomForestClassifier(**params, random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    return accuracy_score(y_test, y_pred)

# %%
study_rf = optuna.create_study(direction="maximize")
study_rf.optimize(objective_rf, n_trials=30)
best_rf_params = study_rf.best_params

# %%
rf_model = RandomForestClassifier(**best_rf_params, random_state=42)
rf_model.fit(X_train, y_train)


# %%
y_pred_rf = rf_model.predict(X_test)
print(f"Acurácia da Random Forest: {accuracy_score(y_test, y_pred_rf):.2f}")
print("Matriz de Confusão:")
print(confusion_matrix(y_test, y_pred_rf))
print("Relatório de Classificação:")
print(classification_report(y_test, y_pred_rf))


# %%
def objective_xgb(trial):
    params = {
        "n_estimators": trial.suggest_int("n_estimators", 50, 300),
        "max_depth": trial.suggest_int("max_depth", 3, 10),
        "learning_rate": trial.suggest_loguniform("learning_rate", 0.01, 0.3),
        "subsample": trial.suggest_uniform("subsample", 0.5, 1.0),
        "colsample_bytree": trial.suggest_uniform("colsample_bytree", 0.5, 1.0),
        "gamma": trial.suggest_uniform("gamma", 0, 0.5),
        "min_child_weight": trial.suggest_int("min_child_weight", 1, 10),
        "reg_alpha": trial.suggest_uniform("reg_alpha", 0, 1),
        "eval_metric": "logloss",
        "objective": "binary:logistic",
    }

    model = XGBClassifier(**params, random_state=42)
    model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
    y_pred = model.predict(X_test)
    return accuracy_score(y_test, y_pred)

# %%
study_xgb = optuna.create_study(direction="maximize")
study_xgb.optimize(objective_xgb, n_trials=100)  # Aumentar o número de tentativas

# %%

# Melhor modelo XGBoost encontrado
best_xgb_params = study_xgb.best_params
xgb_best = XGBClassifier(
    **best_xgb_params,
    random_state=42,
    eval_metric="logloss",
    objective="binary:logistic",
)
xgb_best.fit(X_train, y_train)


# %%
# Avaliar desempenho final do XGBoost
y_pred_xgb = xgb_best.predict(X_test)
print(f"Acurácia do XGBoost: {accuracy_score(y_test, y_pred_xgb):.2f}")
print(confusion_matrix(y_test, y_pred_xgb))
print(classification_report(y_test, y_pred_xgb))


