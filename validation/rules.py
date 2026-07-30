import re
from datetime import datetime

class ClinicalValidationRules:
    """Configurable Rule Engine for Clinical Trial Data Quality Monitoring."""

    RULES_CONFIG = {
        'AGE_RANGE': {
            'rule_id': 'RULE_01',
            'category': 'Invalid / Out-of-Bound Values',
            'min_val': 0,
            'max_val': 120,
            'penalty': 90,
            'severity': 'High',
            'description': "Patient age must be between 0 and 120 years."
        },
        'WEIGHT_RANGE': {
            'rule_id': 'RULE_02',
            'category': 'Invalid / Out-of-Bound Values',
            'min_val': 20.0,
            'max_val': 250.0,
            'penalty': 70,
            'severity': 'High',
            'description': "Weight must be between 20.0 kg and 250.0 kg."
        },
        'DOSE_POSITIVE': {
            'rule_id': 'RULE_03',
            'category': 'Invalid / Out-of-Bound Values',
            'min_val': 0,
            'penalty': 80,
            'severity': 'High',
            'description': "Medication dose cannot be negative."
        },
        'HEART_RATE_RANGE': {
            'rule_id': 'RULE_04',
            'category': 'Invalid / Out-of-Bound Values',
            'min_val': 30,
            'max_val': 220,
            'penalty': 50,
            'severity': 'Medium',
            'description': "Heart rate must be between 30 and 220 bpm."
        },
        'SYSTOLIC_BP_RANGE': {
            'rule_id': 'RULE_05',
            'category': 'Invalid / Out-of-Bound Values',
            'min_val': 60,
            'max_val': 250,
            'penalty': 50,
            'severity': 'Medium',
            'description': "Systolic Blood Pressure must be between 60 and 250 mmHg."
        },
        'DIASTOLIC_BP_RANGE': {
            'rule_id': 'RULE_06',
            'category': 'Invalid / Out-of-Bound Values',
            'min_val': 30,
            'max_val': 150,
            'penalty': 50,
            'severity': 'Medium',
            'description': "Diastolic Blood Pressure must be between 30 and 150 mmHg."
        },
        'FUTURE_DATE': {
            'rule_id': 'RULE_07',
            'category': 'Date & Sequence Inconsistencies',
            'penalty': 60,
            'severity': 'High',
            'description': "Visit or event dates cannot be in the future."
        },
        'VISIT_SEQUENCE': {
            'rule_id': 'RULE_08',
            'category': 'Date & Sequence Inconsistencies',
            'penalty': 60,
            'severity': 'High',
            'description': "Current visit date must occur on or after previous visit date."
        },
        'PREGNANT_MALE': {
            'rule_id': 'RULE_09',
            'category': 'Logical & Clinical Inconsistencies',
            'penalty': 85,
            'severity': 'Critical',
            'description': "Male patients cannot have pregnancy status marked as 'Yes'."
        },
        'BMI_MISMATCH': {
            'rule_id': 'RULE_10',
            'category': 'Cross-Field Inconsistencies',
            'penalty': 40,
            'severity': 'Medium',
            'description': "Calculated BMI does not match reported Weight and Height."
        },
        'DUPLICATE_RECORD': {
            'rule_id': 'RULE_11',
            'category': 'Duplicate Records',
            'penalty': 20,
            'severity': 'Low',
            'description': "Identical record or duplicate Patient ID entry detected."
        },
        'MISSING_MANDATORY': {
            'rule_id': 'RULE_12',
            'category': 'Missing Values',
            'penalty': 10,
            'severity': 'Low',
            'description': "Mandatory clinical field is missing or null."
        },
        'INVALID_GENDER': {
            'rule_id': 'RULE_13',
            'category': 'Invalid / Out-of-Bound Values',
            'penalty': 30,
            'severity': 'Low',
            'description': "Gender must be one of: Male, Female, Other, Unknown."
        }
    }
