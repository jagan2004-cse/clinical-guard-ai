class ClinicalExplanationGenerator:
    """Generates Human-Readable Explainable AI (XAI) Justifications & Recommendations."""

    @staticmethod
    def generate_explanation(record_row, rule_violations, is_ai_anomaly, ai_score, ai_confidence, feature_importance):
        explanations = []

        # 1. Rule-based explanations
        for rule in rule_violations:
            rule_id = rule.get('rule_id', 'RULE')
            category = rule.get('category', 'Validation Error')
            orig_val = rule.get('original_value', 'N/A')
            expected = rule.get('expected_range', 'Per Protocol')
            desc = rule.get('description', '')

            explanation_text = (
                f"[{rule_id} - {category}] Original Value: '{orig_val}'. Expected Range: {expected}. "
                f"Flagged because: {desc} Suggested Action: Verify source document and re-enter correct value."
            )
            explanations.append(explanation_text)

        # 2. AI Isolation Forest multivariate outlier explanation
        if is_ai_anomaly:
            top_feats = []
            if feature_importance and isinstance(feature_importance, dict):
                for feat, z_val in feature_importance.items():
                    top_feats.append(f"{feat} (Z-Score: {z_val})")
            
            feat_str = ", ".join(top_feats) if top_feats else "Multivariate vitals & lab vector"
            
            ai_exp = (
                f"[AI Anomaly Model] Flagged by Isolation Forest with Anomaly Score {ai_score}/100 "
                f"({ai_confidence}% confidence). Key contributing features: {feat_str}. "
                f"Suggested Action: Perform clinical review for potential adverse event or data entry typo."
            )
            explanations.append(ai_exp)

        if not explanations:
            return "No data quality or statistical anomalies detected. Data complies with protocol validation rules."

        return " | ".join(explanations)
