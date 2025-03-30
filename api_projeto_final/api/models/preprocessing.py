import pandas as pd
import numpy as np
import logging

logger = logging.getLogger("StrokeAPI")


class Preprocessor:
    def __init__(self):
        self.model_expected_columns = [
            "gender",
            "age",
            "hypertension",
            "heart_disease",
            "ever_married",
            "Residence_type",
            "avg_glucose_level",
            "bmi",
            "work_type_Private",
            "work_type_Self-employed",
            "work_type_children",
            "smoking_status_formerly smoked",
            "smoking_status_never smoked",
            "smoking_status_smokes",
        ]

    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        try:
            df = data.copy()
            logger.debug(f"Input columns: {df.columns.tolist()}")

            required_cols = [
                "gender",
                "work_type",
                "smoking_status",
                "ever_married",
                "Residence_type",
            ]
            # Add missing columns with default values
            for col in required_cols:
                if col not in df.columns:
                    logger.warning(f"Column {col} missing, adding default value")
                    if col == "gender":
                        df[col] = "Male"
                    elif col == "work_type":
                        df[col] = "Private"
                    elif col == "smoking_status":
                        df[col] = "never smoked"
                    elif col == "ever_married":
                        df[col] = "Yes"
                    elif col == "Residence_type":
                        df[col] = "Urban"

            # Encode categorical columns to numerical
            df['gender'] = df['gender'].map({'Male': 1, 'Female': 0}).fillna(1).astype(int)
            df['ever_married'] = df['ever_married'].map({'Yes': 1, 'No': 0}).fillna(1).astype(int)
            df['Residence_type'] = df['Residence_type'].map({'Urban': 1, 'Rural': 0}).fillna(1).astype(int)

            # One-hot encode work_type and smoking_status
            work_types = ["Never_worked", "Private", "Self-employed", "children"]
            for wt in work_types:
                df[f"work_type_{wt}"] = (df["work_type"] == wt).astype(int)

            smoking_statuses = ["formerly smoked", "never smoked", "smokes"]
            for ss in smoking_statuses:
                df[f"smoking_status_{ss}"] = (df["smoking_status"] == ss).astype(int)

            # Ensure all model expected columns are present
            result_df = pd.DataFrame(index=df.index)
            for col in self.model_expected_columns:
                if col in df.columns:
                    result_df[col] = df[col]
                else:
                    # Handle missing columns by setting appropriate defaults
                    if col.startswith("work_type_") or col.startswith("smoking_status_"):
                        result_df[col] = 0
                    else:
                        result_df[col] = 0  # This handles any other missing numerical columns

            logger.debug(f"Output columns: {result_df.columns.tolist()}")
            return result_df[self.model_expected_columns]

        except Exception as e:
            logger.error(f"Error in preprocessing: {str(e)}", exc_info=True)
            raise RuntimeError(f"Preprocessing error: {str(e)}")