import os
import pandas as pd
import numpy as np
from datetime import datetime
from upload.models import Dataset
from upload.services import DatasetParserService
from dashboard.models import AnomalyRecord, AuditLog
from validation.rules import ClinicalValidationRules
from anomaly.model import ClinicalIsolationForestDetector
from risk.scoring import ClinicalRiskEngine
from risk.explain import ClinicalExplanationGenerator

class ClinicalAnalysisPipeline:
    """Full Orchestrator Service: Ingestion -> Rule Validation -> AI Anomaly Detection -> Risk Scoring -> XAI -> Save."""

    @staticmethod
    def run_full_pipeline(dataset_obj):
        file_path = dataset_obj.file.path
        
        # 1. Read dataset
        df = DatasetParserService.read_dataset_to_df(file_path, dataset_obj.file_format)
        
        # Ensure metadata updated
        DatasetParserService.process_and_save_dataset(dataset_obj, file_path)

        # 2. Run AI Isolation Forest Anomaly Detector
        ai_detector = ClinicalIsolationForestDetector(contamination=0.1, n_estimators=100)
        ai_results = ai_detector.fit_predict(df)

        is_ai_anomalies = ai_results['is_anomaly']
        ai_scores = ai_results['anomaly_score']
        ai_confidences = ai_results['confidence']
        feature_importances = ai_results['feature_importance']

        # Clear existing anomalies for this dataset
        dataset_obj.anomalies.all().delete()

        new_anomalies = []
        
        # Detect exact duplicates
        duplicate_mask = df.duplicated(keep=False)

        # Iterate over records
        for idx, row in df.iterrows():
            patient_id = str(row.get('Patient_ID', f"PAT-{idx+1000}"))
            visit_num = str(row.get('Visit_Number', 'Baseline'))
            site_id = str(row.get('Site_ID', 'Site_001'))

            rule_violations = []

            # Rule 1: Age check
            if 'Age' in row and pd.notnull(row['Age']):
                try:
                    age = float(row['Age'])
                    if age < 0 or age > 120:
                        rule = ClinicalValidationRules.RULES_CONFIG['AGE_RANGE'].copy()
                        rule['original_value'] = str(age)
                        rule['expected_range'] = '0 - 120 years'
                        rule_violations.append(rule)
                except (ValueError, TypeError):
                    pass

            # Rule 2: Weight check
            if 'Weight_kg' in row and pd.notnull(row['Weight_kg']):
                try:
                    weight = float(row['Weight_kg'])
                    if weight < 20.0 or weight > 250.0:
                        rule = ClinicalValidationRules.RULES_CONFIG['WEIGHT_RANGE'].copy()
                        rule['original_value'] = str(weight)
                        rule['expected_range'] = '20.0 - 250.0 kg'
                        rule_violations.append(rule)
                except (ValueError, TypeError):
                    pass

            # Rule 3: Dose check
            if 'Dose_mg' in row and pd.notnull(row['Dose_mg']):
                try:
                    dose = float(row['Dose_mg'])
                    if dose < 0:
                        rule = ClinicalValidationRules.RULES_CONFIG['DOSE_POSITIVE'].copy()
                        rule['original_value'] = str(dose)
                        rule['expected_range'] = '>= 0 mg'
                        rule_violations.append(rule)
                except (ValueError, TypeError):
                    pass

            # Rule 4: Heart Rate check
            if 'Heart_Rate' in row and pd.notnull(row['Heart_Rate']):
                try:
                    hr = float(row['Heart_Rate'])
                    if hr < 30 or hr > 220:
                        rule = ClinicalValidationRules.RULES_CONFIG['HEART_RATE_RANGE'].copy()
                        rule['original_value'] = str(hr)
                        rule['expected_range'] = '30 - 220 bpm'
                        rule_violations.append(rule)
                except (ValueError, TypeError):
                    pass

            # Rule 5 & 6: BP Range checks
            if 'Systolic_BP' in row and pd.notnull(row['Systolic_BP']):
                try:
                    sys_bp = float(row['Systolic_BP'])
                    if sys_bp < 60 or sys_bp > 250:
                        rule = ClinicalValidationRules.RULES_CONFIG['SYSTOLIC_BP_RANGE'].copy()
                        rule['original_value'] = str(sys_bp)
                        rule['expected_range'] = '60 - 250 mmHg'
                        rule_violations.append(rule)
                except (ValueError, TypeError):
                    pass

            if 'Diastolic_BP' in row and pd.notnull(row['Diastolic_BP']):
                try:
                    dia_bp = float(row['Diastolic_BP'])
                    if dia_bp < 30 or dia_bp > 150:
                        rule = ClinicalValidationRules.RULES_CONFIG['DIASTOLIC_BP_RANGE'].copy()
                        rule['original_value'] = str(dia_bp)
                        rule['expected_range'] = '30 - 150 mmHg'
                        rule_violations.append(rule)
                except (ValueError, TypeError):
                    pass

            # Rule 9: Pregnant Male check
            gender = str(row.get('Gender', '')).strip().title()
            pregnant = str(row.get('Pregnant', '')).strip().title()
            if gender == 'Male' and pregnant == 'Yes':
                rule = ClinicalValidationRules.RULES_CONFIG['PREGNANT_MALE'].copy()
                rule['original_value'] = f"Gender={gender}, Pregnant={pregnant}"
                rule['expected_range'] = 'Pregnant=No for Males'
                rule_violations.append(rule)

            # Rule 11: Duplicate record check
            if duplicate_mask.iloc[idx]:
                rule = ClinicalValidationRules.RULES_CONFIG['DUPLICATE_RECORD'].copy()
                rule['original_value'] = 'Duplicate Row'
                rule['expected_range'] = 'Unique Record'
                rule_violations.append(rule)

            is_ai_anom = is_ai_anomalies[idx]
            ai_score = ai_scores[idx]
            ai_conf = ai_confidences[idx]
            feat_imp = feature_importances[idx]

            # Calculate unified risk score
            risk_res = ClinicalRiskEngine.calculate_record_risk(rule_violations, ai_score, is_ai_anom)

            # Flag record if risk score > 30 or rule violation present or AI flagged
            if risk_res['overall_risk_score'] > 30.0 or len(rule_violations) > 0 or is_ai_anom:
                explanation_str = ClinicalExplanationGenerator.generate_explanation(
                    row, rule_violations, is_ai_anom, ai_score, ai_conf, feat_imp
                )

                issue_cat = rule_violations[0]['category'] if rule_violations else 'AI Isolation Forest Outlier'
                rule_trig = rule_violations[0]['rule_id'] if rule_violations else 'AI_MODEL'
                orig_val = rule_violations[0].get('original_value', 'Multivariate Vector') if rule_violations else 'Statistical Outlier'
                exp_range = rule_violations[0].get('expected_range', 'Normal Population Range') if rule_violations else 'Population Norm'

                anomaly_rec = AnomalyRecord(
                    dataset=dataset_obj,
                    record_index=idx,
                    patient_id=patient_id,
                    visit_number=visit_num,
                    site_id=site_id,
                    issue_category=issue_cat,
                    rule_triggered=rule_trig,
                    original_value=orig_val,
                    expected_range=exp_range,
                    risk_score=risk_res['overall_risk_score'],
                    risk_level=risk_res['risk_level'],
                    ai_confidence=ai_conf,
                    explanation=explanation_str,
                    reviewer_status='Open'
                )
                new_anomalies.append(anomaly_rec)

        # Bulk save anomalies
        AnomalyRecord.objects.bulk_create(new_anomalies)

        # Audit Log
        AuditLog.objects.create(
            user=dataset_obj.uploader,
            action=f"Analyzed Dataset '{dataset_obj.title}'",
            details=f"Processed {len(df)} records. Generated {len(new_anomalies)} anomaly records."
        )

        return len(new_anomalies)
