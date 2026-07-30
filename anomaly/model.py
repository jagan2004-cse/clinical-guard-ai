import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

class ClinicalIsolationForestDetector:
    """Isolation Forest Unsupervised AI Anomaly Detector for Clinical Data."""

    PREFERRED_NUMERIC_FEATURES = [
        'Age', 'Weight_kg', 'Height_cm', 'Dose_mg', 'Heart_Rate',
        'Systolic_BP', 'Diastolic_BP', 'BMI', 'Hemoglobin',
        'WBC_Count', 'Platelet_Count', 'ALT', 'AST', 'Creatinine'
    ]

    def __init__(self, contamination=0.1, n_estimators=100, random_state=42):
        self.contamination = contamination
        self.n_estimators = n_estimators
        self.random_state = random_state
        self.model = IsolationForest(
            contamination=self.contamination,
            n_estimators=self.n_estimators,
            random_state=self.random_state
        )
        self.scaler = StandardScaler()
        self.imputer = SimpleImputer(strategy='median')
        self.feature_names = []

    def fit_predict(self, df):
        """
        Fits Isolation Forest on DataFrame numeric features and calculates:
        - is_anomaly (bool)
        - anomaly_score (0.0 to 100.0)
        - confidence_pct (0.0 to 100.0)
        - top_feature_contribution (dict of per-record top anomalous features)
        """
        # Select numeric columns available in df
        available_features = [col for col in self.PREFERRED_NUMERIC_FEATURES if col in df.columns]
        
        # If preferred features aren't present, pick any numeric columns
        if len(available_features) < 2:
            available_features = [col for col in df.columns if pd.api.types.is_numeric_dtype(df[col])]

        if len(available_features) < 1:
            # Fallback if no numeric columns found
            n_samples = len(df)
            return {
                'is_anomaly': [False] * n_samples,
                'anomaly_score': [0.0] * n_samples,
                'confidence': [90.0] * n_samples,
                'feature_importance': [{}] * n_samples
            }

        self.feature_names = available_features
        X_raw = df[available_features].values
        
        # Impute missing values with median
        X_imputed = self.imputer.fit_transform(X_raw)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X_imputed)

        # Fit Isolation Forest
        self.model.fit(X_scaled)
        
        # Predict (-1 for outlier/anomaly, 1 for normal)
        predictions = self.model.predict(X_scaled)
        
        # Decision function raw scores (negative values are more anomalous)
        raw_scores = self.model.decision_function(X_scaled)

        # Normalize raw decision scores to 0 - 100 scale (higher = more anomalous)
        min_score = raw_scores.min()
        max_score = raw_scores.max()
        
        if max_score > min_score:
            # Shift & invert so minimum raw score maps to 100 (high risk) and max raw score maps to 0
            normalized_scores = 100.0 * (1.0 - (raw_scores - min_score) / (max_score - min_score))
        else:
            normalized_scores = np.zeros(len(df))

        is_anomaly_flags = [bool(p == -1) for p in predictions]

        # Calculate per-record feature attribution (distance from population median)
        feature_medians = np.median(X_scaled, axis=0)
        feature_stds = np.std(X_scaled, axis=0) + 1e-5
        
        feature_contributions = []
        for i in range(len(df)):
            row_deviations = np.abs(X_scaled[i] - feature_medians) / feature_stds
            # Get top 2 features with highest z-score deviation
            top_indices = np.argsort(row_deviations)[::-1][:2]
            
            contrib_dict = {}
            for idx in top_indices:
                feat_name = self.feature_names[idx]
                z_score = round(float(row_deviations[idx]), 2)
                if z_score > 1.5:  # Only report significant deviations
                    contrib_dict[feat_name] = z_score
            
            feature_contributions.append(contrib_dict)

        # Calculate AI Confidence level
        confidences = []
        for i, is_anom in enumerate(is_anomaly_flags):
            score = normalized_scores[i]
            if is_anom:
                conf = min(99.0, 75.0 + (score / 4.0))
            else:
                conf = min(99.0, 80.0 + ((100 - score) / 5.0))
            confidences.append(round(conf, 1))

        return {
            'is_anomaly': is_anomaly_flags,
            'anomaly_score': [round(float(s), 1) for s in normalized_scores],
            'confidence': confidences,
            'feature_importance': feature_contributions
        }
