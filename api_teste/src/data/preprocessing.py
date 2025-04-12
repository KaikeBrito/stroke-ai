# src/data/preprocessing.py
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
import joblib
from typing import Dict, Tuple, List, Any, Union


class DataPreprocessor:
    def __init__(self, scaler_path=None, encoder_path=None, feature_columns_path=None):
        """Initialize the preprocessor with optional paths to saved transformers."""
        self.scaler = None
        self.encoder = None
        self.feature_columns = None

        if scaler_path:
            self.scaler = joblib.load(scaler_path)
        if encoder_path:
            self.encoder = joblib.load(encoder_path)
        if feature_columns_path:
            self.feature_columns = joblib.load(feature_columns_path)

    def fit(self, df: pd.DataFrame) -> "DataPreprocessor":
        """Fit preprocessing pipeline on training data."""
        # Handle categorical variables - ADD gender to categorical columns
        categorical_cols = [
            "gender",
            "work_type",
            "smoking_status",
        ]  # Added gender here

        # Make sure categorical columns exist and are properly formatted
        for col in categorical_cols:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip().str.lower()

        # Binary encoding for specific columns - REMOVE gender from here
        # if "gender" in df.columns:  # Remove this part
        #     df["gender"] = df["gender"].map({"male": 0, "female": 1})
        if "ever_married" in df.columns:
            df["ever_married"] = df["ever_married"].map({"No": 0, "Yes": 1})
        if "Residence_type" in df.columns:
            df["Residence_type"] = df["Residence_type"].map({"Rural": 0, "Urban": 1})

        # Rest of your code remains the same...
        # Create and fit encoder for categorical variables
        cat_cols_present = [col for col in categorical_cols if col in df.columns]
        if cat_cols_present:
            self.encoder = OneHotEncoder(
                drop="first", sparse_output=False, handle_unknown="ignore"
            )
            self.encoder.fit(df[cat_cols_present])

        # Create and fit scaler for numerical variables
        numeric_cols = ["age", "avg_glucose_level", "bmi"]
        num_cols_present = [col for col in numeric_cols if col in df.columns]
        if num_cols_present:
            self.scaler = StandardScaler()
            self.scaler.fit(df[num_cols_present])

        # Store feature columns order for prediction
        processed_df = self.transform(df, fit=False)
        self.feature_columns = processed_df.columns.tolist()
        if "stroke" in self.feature_columns:
            self.feature_columns.remove("stroke")

        return self

    def transform(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        """Transform data using the preprocessing pipeline."""
        # Make a copy to avoid modifying original data
        df_copy = df.copy()

        # 1. Handle categorical variables - ADD gender here
        categorical_cols = ["gender", "work_type", "smoking_status"]  # Added gender

        # Format categorical columns
        for col in categorical_cols:
            if col in df_copy.columns:
                df_copy[col] = df_copy[col].astype(str).str.strip().str.lower()

        # 2. Handle binary encoding - REMOVE gender from here
        binary_mappings = {
            # "gender": {"male": 0, "female": 1},  # Remove this line
            "ever_married": {"No": 0, "Yes": 1},
            "Residence_type": {"Rural": 0, "Urban": 1},
        }

        # Rest of your code remains the same...
        for col, mapping in binary_mappings.items():
            if col in df_copy.columns:
                # Normalizar a entrada (converter para minúsculas)
                if df_copy[col].dtype == object:
                    df_copy[col] = df_copy[col].str.lower()

                # Aplicar o mapeamento com tratamento para valores não encontrados
                df_copy[col] = df_copy[col].map(mapping)

                # Handle unknown values
                if df_copy[col].isna().any():
                    # Use most common value as default
                    most_common = 0 if pd.Series(mapping.values()).mean() < 0.5 else 1
                    df_copy[col] = df_copy[col].fillna(most_common)

        # 3. Apply One-Hot Encoding to categorical variables
        cat_cols_present = [col for col in categorical_cols if col in df_copy.columns]
        if cat_cols_present and self.encoder:
            # Verificar se precisamos preencher valores ausentes nas colunas categóricas
            for col in cat_cols_present:
                if df_copy[col].isna().any():
                    df_copy[col] = df_copy[col].fillna("unknown")

            try:
                encoded_data = self.encoder.transform(df_copy[cat_cols_present])
                encoded_df = pd.DataFrame(
                    encoded_data,
                    columns=self.encoder.get_feature_names_out(cat_cols_present),
                )
                # Drop original categorical columns and add encoded ones
                df_copy = df_copy.drop(columns=cat_cols_present)
                df_copy = pd.concat([df_copy, encoded_df], axis=1)
            except Exception as e:
                # Em caso de erro no encoding, registrar e continuar com colunas originais
                print(f"Error in one-hot encoding: {str(e)}")
                print(f"Categorical columns present: {cat_cols_present}")
                print(
                    f"First few rows of categorical data:\n{df_copy[cat_cols_present].head()}"
                )

        # 4. Handle missing values
        df_copy = df_copy.replace([np.inf, -np.inf], np.nan)

        # Simple imputation
        for col in df_copy.columns:
            if df_copy[col].dtype in [np.float64, np.int64]:
                df_copy[col] = df_copy[col].fillna(
                    df_copy[col].median() if not df_copy[col].empty else 0
                )
            else:
                df_copy[col] = df_copy[col].fillna(
                    df_copy[col].mode()[0] if not df_copy[col].mode().empty else 0
                )

        # 5. Apply scaling to numerical variables
        numeric_cols = ["age", "avg_glucose_level", "bmi"]
        num_cols_present = [col for col in numeric_cols if col in df_copy.columns]

        if num_cols_present and self.scaler:
            df_copy[num_cols_present] = self.scaler.transform(df_copy[num_cols_present])

        # 6. Ensure all feature columns are present in the correct order
        if fit == False and self.feature_columns:
            # Create missing columns with zeros
            for col in self.feature_columns:
                if col not in df_copy.columns:
                    df_copy[col] = 0

            # Reorder columns to match training data
            return df_copy[self.feature_columns]

        return df_copy

    def save(self, scaler_path, encoder_path, feature_columns_path):
        """Save the preprocessor components to disk."""
        if self.scaler:
            joblib.dump(self.scaler, scaler_path)
        if self.encoder:
            joblib.dump(self.encoder, encoder_path)
        if self.feature_columns:
            joblib.dump(self.feature_columns, feature_columns_path)

    @classmethod
    def load(cls, scaler_path, encoder_path, feature_columns_path):
        """Load a preprocessor with saved components."""
        return cls(
            scaler_path=scaler_path,
            encoder_path=encoder_path,
            feature_columns_path=feature_columns_path,
        )

    def process_input_data(self, input_data: Dict[str, Any]) -> pd.DataFrame:
        """Process a single record (from API) into a DataFrame ready for prediction."""
        # Convert single record to DataFrame
        input_df = pd.DataFrame([input_data])
        
        print(f"Input data before processing: {input_data}")
        
        # Make a copy to avoid modifying original data
        df_copy = input_df.copy()
        
        # Normalizar todas as strings para minúsculo de forma consistente
        string_cols = ["gender", "ever_married", "work_type", "Residence_type", "smoking_status"]
        for col in string_cols:
            if col in df_copy.columns and df_copy[col].dtype == object:
                df_copy[col] = df_copy[col].astype(str).str.strip().str.lower()
        
        # 1. Handle binary encoding columns
        binary_mappings = {
            "ever_married": {"No": 0, "Yes": 1},  # Minúsculo aqui
            "Residence_type": {"Rural": 0, "Urban": 1},  # Minúsculo aqui
        }
        
        for col, mapping in binary_mappings.items():
            if col in df_copy.columns:
                # Apply mapping with handling for values not found
                df_copy[col] = df_copy[col].map(mapping)
                
                # Handle unknown values
                if df_copy[col].isna().any():
                    most_common = 0 if pd.Series(mapping.values()).mean() < 0.5 else 1
                    df_copy[col] = df_copy[col].fillna(most_common)
        
        # 2. Handle work_type column - ALTERADO PARA MINÚSCULO
        if "work_type" in df_copy.columns:
            work_type_val = df_copy["work_type"].iloc[0]
            df_copy["work_type_children"] = 1 if work_type_val == "Children" else 0
            df_copy["work_type_govt_job"] = 1 if work_type_val == "Govt_job" else 0
            df_copy["work_type_never_worked"] = 1 if work_type_val == "Never_worked" else 0
            df_copy["work_type_private"] = 1 if work_type_val == "Private" else 0
            df_copy["work_type_self-employed"] = 1 if work_type_val == "Self-employed" else 0
            # Remove original column
            df_copy = df_copy.drop(columns=["work_type"])
        
        # 3. Handle smoking_status column
        if "smoking_status" in df_copy.columns:
            smoking_val = df_copy["smoking_status"].iloc[0]
            df_copy["smoking_status_formerly smoked"] = 1 if smoking_val == "formerly smoked" else 0
            df_copy["smoking_status_never smoked"] = 1 if smoking_val == "never smoked" else 0
            df_copy["smoking_status_smokes"] = 1 if smoking_val == "smokes" else 0
            df_copy["smoking_status_unknown"] = 1 if smoking_val == "unknown" else 0
            # Remove original column
            df_copy = df_copy.drop(columns=["smoking_status"])
        
        # 4. Handle gender column - ALTERADO PARA MINÚSCULO
        if "gender" in df_copy.columns:
            gender_val = df_copy["gender"].iloc[0]
            df_copy["gender_female"] = 1 if gender_val == "Female" else 0
            df_copy["gender_male"] = 1 if gender_val == "Male" else 0
            df_copy["gender_other"] = 1 if gender_val == "Other" else 0
            # Remove original column
            df_copy = df_copy.drop(columns=["gender"])
        
        # 5. Handle numerical columns
        numeric_cols = ["age", "avg_glucose_level", "bmi"]
        num_cols_present = [col for col in numeric_cols if col in df_copy.columns]
        
        if num_cols_present and self.scaler:
            # Ensure data is in correct format for scaling
            df_copy[num_cols_present] = df_copy[num_cols_present].astype(float)
            df_copy[num_cols_present] = self.scaler.transform(df_copy[num_cols_present])
        
        # 6. Ensure all feature columns are present in the correct order
        if self.feature_columns:
            # Create missing columns with zeros
            for col in self.feature_columns:
                if col not in df_copy.columns:
                    df_copy[col] = 0
            
            # Reorder columns to match training data
            df_copy = df_copy[self.feature_columns]
        
        # For debugging, print the processed columns
        print("=== Processed Data Columns ===")
        print(df_copy.columns.tolist())
        print(f"Final shape: {df_copy.shape}")
        
        return df_copy
    def _fallback_processing(self, input_df: pd.DataFrame) -> pd.DataFrame:
        """Método alternativo de processamento em caso de falha no pipeline principal."""
        # Garantir que as colunas estejam no formato correto
        if self.feature_columns:
            result = pd.DataFrame(columns=self.feature_columns)
            result.loc[0] = 0  # Preencher com zeros como fallback

            # Copiar valores numéricos que existem no input
            numeric_cols = [
                "age",
                "avg_glucose_level",
                "bmi",
                "hypertension",
                "heart_disease",
            ]
            for col in numeric_cols:
                if col in input_df.columns and col in result.columns:
                    try:
                        result[col] = float(input_df[col].iloc[0])
                    except:
                        pass  # Manter o valor zero se não conseguir converter

            return result
        else:
            # Se não temos informações sobre as colunas, retornar o DataFrame original
            return input_df
