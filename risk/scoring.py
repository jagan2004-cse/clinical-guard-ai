class ClinicalRiskEngine:
    """Combines Rule Violations & AI Anomaly Scores into Unified 0-100 Risk Score."""

    @staticmethod
    def calculate_record_risk(rule_violations, ai_score, is_ai_anomaly):
        """
        Calculates overall record risk score (0 to 100) and risk level tier.
        
        Rule Penalties:
        - Missing value: 10
        - Duplicate record: 20
        - Negative dose: 80
        - Impossible age (>120): 90
        - Future visit: 60
        - Invalid BP: 50
        """
        # Sum penalty points from all triggered rules
        rule_penalty_sum = sum(v.get('penalty', 10) for v in rule_violations)

        # Base score from rule penalties (capped at 100)
        rule_score = min(100.0, rule_penalty_sum)

        # Hybrid weighting: 60% Rule Violations + 40% AI Anomaly Score
        if rule_violations and is_ai_anomaly:
            # Both rule engine and AI flagged issue -> boost risk
            combined_score = max(rule_score, (0.6 * rule_score + 0.4 * ai_score) * 1.15)
        elif rule_violations:
            combined_score = max(rule_score, 0.7 * rule_score + 0.3 * ai_score)
        elif is_ai_anomaly:
            # Pure AI ML outlier
            combined_score = max(45.0, ai_score * 0.85)
        else:
            # Clean record
            combined_score = min(25.0, ai_score * 0.2)

        final_risk_score = round(min(100.0, max(0.0, combined_score)), 1)

        # Categorize Risk Level
        if final_risk_score <= 30.0:
            risk_level = 'Green'
            risk_label = 'Low Risk'
            badge_class = 'bg-success'
        elif final_risk_score <= 60.0:
            risk_level = 'Yellow'
            risk_label = 'Medium Risk'
            badge_class = 'bg-warning text-dark'
        elif final_risk_score <= 80.0:
            risk_level = 'Orange'
            risk_label = 'High Risk'
            badge_class = 'bg-orange text-white'
        else:
            risk_level = 'Red'
            risk_label = 'Critical Risk'
            badge_class = 'bg-danger'

        return {
            'overall_risk_score': final_risk_score,
            'risk_level': risk_level,
            'risk_label': risk_label,
            'badge_class': badge_class
        }
