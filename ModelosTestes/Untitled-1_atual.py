# %%
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np

# Carregar dados
df = pd.read_csv("../Dados_processados/dataset_overfiting_atualizado.csv")

# 1. Calcular correlações com a variável alvo (Diagnosis)
corr_matrix = df.corr(numeric_only=True)
target_corr = corr_matrix[["stroke"]].sort_values(by="stroke", ascending=False)

# 2. Selecionar top 15 positivas e top 5 negativas
top_positive = target_corr.head(15)
top_negative = target_corr.tail(5)

# 3. Combinar usando pd.concat (substitui o append)
combined_corr = pd.concat([top_positive, top_negative])

# 4. Plotar
plt.figure(figsize=(10, 8))
sns.heatmap(
    combined_corr, annot=True, cmap="coolwarm", fmt=".2f", annot_kws={"size": 10}
)
plt.title(
    "Top 15 Correlações Positivas e Top 5 Negativas com Diagnóstico de AVC", pad=20
)
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()

# %%
from sklearn.decomposition import PCA
from statsmodels.stats.outliers_influence import variance_inflation_factor

# --------------------------------------
# 2. Definir a lista de features para análise de VIF
# --------------------------------------
features_vif = [
    "age",
    "avg_glucose_level",
    "gender",
    "work_type_Self-employed",
    "hypertension",
    "smoking_status_smokes",
    "work_type_Private",
    "smoking_status_formerly smoked",
    "bmi",
    "heart_disease",
    "work_type_children",
]

# --------------------------------------
# 3. Verificar se as colunas existem no DataFrame
# --------------------------------------
missing_features = [col for col in features_vif if col not in df.columns]
if missing_features:
    print(f"❌ Erro: Features não encontradas: {missing_features}")
    print("Certifique-se de criar essas features antes de prosseguir.")
    exit()
else:
    print("✅ Todas as features estão presentes no DataFrame.")

# --------------------------------------
# 4. Filtrar e limpar os dados
# --------------------------------------
df_clean = df[features_vif].copy()

# Converter para numérico e tratar valores inválidos
df_clean = df_clean.apply(pd.to_numeric, errors="coerce")
df_clean = df_clean.replace([np.inf, -np.inf], np.nan)
df_clean = df_clean.dropna()

# --------------------------------------
# 5. Verificar dados após limpeza
# --------------------------------------
if df_clean.empty:
    print(
        "❌ Erro: Nenhum dado válido após a limpeza. Verifique valores ausentes ou infinitos."
    )
    exit()
else:
    print(f"📊 Dados restantes após limpeza: {len(df_clean)} linhas.")

# --------------------------------------
# 6. Calcular o VIF
# --------------------------------------
vif_data = pd.DataFrame()
vif_data["Feature"] = features_vif
vif_data["VIF"] = [
    variance_inflation_factor(df_clean.values, i) for i in range(len(features_vif))
]

print("\n📌 Resultados do VIF:")
print(vif_data.sort_values(by="VIF", ascending=False))

# --------------------------------------
# 7. Análise de PCA (Correção da variável X)
# --------------------------------------
# Definir X usando as features limpas e processadas
X = df_clean  # Usar o DataFrame já filtrado e limpo

# Aplicar PCA
pca = PCA(n_components=10)
X_pca = pca.fit_transform(X)

# Variância explicada por cada componente
print("\n📊 Variância explicada acumulada:")
print(pca.explained_variance_ratio_.cumsum())

# %%
(df.head())

# %%
# 1. Verificar e tratar colunas não numéricas
from imblearn.under_sampling import RandomUnderSampler
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from imblearn.over_sampling import SMOTE

# Identificar colunas categóricas
categorical_cols = df.select_dtypes(include=["object", "category"]).columns

encoder = OneHotEncoder(drop="first", sparse_output=False, handle_unknown="ignore")

# Se houver colunas categóricas, aplicar OneHotEncoder
if len(categorical_cols) > 0:
    print(f"Colunas categóricas encontradas: {categorical_cols}")
    encoded_cols = encoder.fit_transform(df[categorical_cols])
    encoded_cols_df = pd.DataFrame(
        encoded_cols, columns=encoder.get_feature_names_out(categorical_cols)
    )

    # Remover colunas categóricas originais e adicionar as codificadas
    df = df.drop(columns=categorical_cols)
    df = pd.concat([df, encoded_cols_df], axis=1)

# 2. Substituir infinitos por NaN e tratar valores ausentes

# Passo crítico: substituir infinitos por NaN
df = df.replace([np.inf, -np.inf], np.nan)

# Remover colunas completamente vazias (se houver)
df = df.dropna(axis=1, how="all")

# 3. Imputação de valores ausentes

# Preencher NaN com a mediana para colunas numéricas
imputer = SimpleImputer(strategy="median")
df_imputed = pd.DataFrame(imputer.fit_transform(df), columns=df.columns)

# 4. Separar features (X) e target (y)
X = df_imputed.drop(columns=["stroke"])
y = df_imputed["stroke"]

# 5. Aplicar SMOTE

smote = SMOTE(sampling_strategy="auto", random_state=42)
X_smote, y_smote = smote.fit_resample(X, y)

# 6. Aplicar RandomUnderSampler (opcional)

under = RandomUnderSampler(sampling_strategy="auto", random_state=42)
X_resampled, y_resampled = under.fit_resample(X_smote, y_smote)

# 7. Verificar o balanceamento
print("Distribuição das classes após resampling:")
print(pd.Series(y_resampled).value_counts())

# %%
from imblearn.under_sampling import RandomUnderSampler, TomekLinks

tl = TomekLinks()
X_resampled, y_resampled = tl.fit_resample(X_resampled, y_resampled)


# %%
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_resampled)


# %%
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y_resampled, test_size=0.2, random_state=42
)

# %%
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import optuna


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
# --------------------------------------
# Avaliação Completa do XGBoost
# --------------------------------------
# Gerar probabilidades e previsões
from sklearn.metrics import (
    balanced_accuracy_score,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)


y_proba_xgb = xgb_best.predict_proba(X_test)[:, 1]  # Probabilidades da classe positiva
y_pred_xgb = xgb_best.predict(X_test)

# Métricas principais
print("\n=== Métricas de Desempenho ===")
print(f"AUC-ROC: {roc_auc_score(y_test, y_proba_xgb):.2f}")
print(f"Log Loss: {log_loss(y_test, y_proba_xgb):.2f}")
print(f"Acurácia Balanceada: {balanced_accuracy_score(y_test, y_pred_xgb):.2f}")
print(f"Precisão (Classe 1): {precision_score(y_test, y_pred_xgb):.2f}")
print(f"Recall (Classe 1): {recall_score(y_test, y_pred_xgb):.2f}")
print(f"F1-Score (Classe 1): {f1_score(y_test, y_pred_xgb):.2f}")

# Matriz de Confusão Normalizada
cm = confusion_matrix(y_test, y_pred_xgb)
cm_normalized = cm.astype("float") / cm.sum(axis=1)[:, np.newaxis]

plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues")
plt.title("Matriz de Confusão Bruta")
plt.xlabel("Previsto")
plt.ylabel("Real")

plt.subplot(1, 2, 2)
sns.heatmap(cm_normalized, annot=True, fmt=".2%", cmap="Blues")
plt.title("Matriz de Confusão Normalizada")
plt.xlabel("Previsto")
plt.ylabel("Real")
plt.tight_layout()
plt.show()

# Curva ROC
fpr, tpr, _ = roc_curve(y_test, y_proba_xgb)
plt.plot(fpr, tpr, label=f"AUC = {roc_auc_score(y_test, y_proba_xgb):.2f}")
plt.plot([0, 1], [0, 1], "k--")
plt.xlabel("Taxa de Falsos Positivos")
plt.ylabel("Taxa de Verdadeiros Positivos")
plt.title("Curva ROC")
plt.legend()
plt.show()

# Relatório de Classificação Detalhado
print("\n=== Relatório de Classificação ===")
print(classification_report(y_test, y_pred_xgb, target_names=["Sem AVC", "Com AVC"]))

# %%
from sklearn.calibration import calibration_curve
from sklearn.metrics import brier_score_loss


def analisar_probabilidades(modelo, X_test, y_test):
    # Gerar probabilidades
    y_proba = modelo.predict_proba(X_test)[:, 1]

    # 1. Métricas de qualidade das probabilidades
    print(f"\nBrier Score: {brier_score_loss(y_test, y_proba):.4f}")
    print(f"Log Loss: {log_loss(y_test, y_proba):.4f}")

    # 2. Gráfico de distribuição de probabilidades
    plt.figure(figsize=(10, 6))
    for label in [0, 1]:
        sns.kdeplot(y_proba[y_test == label], label=f"Classe Real {label}")
    plt.title("Distribuição das Probabilidades Previstas por Classe Real")
    plt.xlabel("Probabilidade Prevista")
    plt.ylabel("Densidade")
    plt.legend()
    plt.show()

    # 3. Curva de Calibração
    prob_true, prob_pred = calibration_curve(y_test, y_proba, n_bins=10)

    plt.figure(figsize=(10, 6))
    plt.plot(prob_pred, prob_true, marker="o", label="Modelo")
    plt.plot([0, 1], [0, 1], linestyle="--", label="Perfeita Calibração")
    plt.title("Curva de Calibração")
    plt.xlabel("Probabilidade Média Prevista")
    plt.ylabel("Fração de Positivos Reais")
    plt.legend()
    plt.grid()
    plt.show()

    # 4. Diagrama de Confiabilidade
    plt.figure(figsize=(10, 6))
    plt.hist(
        y_proba, bins=10, density=True, alpha=0.5, edgecolor="k", label="Distribuição"
    )
    plt.plot(prob_pred, prob_true, marker="o", color="red", label="Calibração")
    plt.title("Diagrama de Confiabilidade")
    plt.xlabel("Probabilidade Prevista")
    plt.ylabel("Densidade/Fração Positivos")
    plt.legend()
    plt.show()


# Uso do método
analisar_probabilidades(xgb_best, X_test, y_test)

# %%
# import joblib
# joblib.dump(xgb_best, 'xgboost_model.pkl')
# joblib.dump(imputer, 'imputer.pkl')
# joblib.dump(scaler, 'scaler.pkl')
# joblib.dump(encoder, 'encoder.pkl')
