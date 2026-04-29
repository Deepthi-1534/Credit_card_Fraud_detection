MITRE_RULES = [
    # (keyword, severity, tactic_id, tactic_name, technique_id, technique_name)
    ("high_amount",      "HIGH",   "TA0040", "Impact",             "T1657", "Financial Theft"),
    ("geo_anomaly",      "MEDIUM", "TA0043", "Reconnaissance",     "T1591", "Gather Victim Org Information"),
    ("rapid_txn",        "MEDIUM", "TA0042", "Resource Development","T1586", "Compromise Accounts"),
    ("account_takeover", "HIGH",   "TA0006", "Credential Access",  "T1110", "Brute Force"),
    ("card_testing",     "MEDIUM", "TA0042", "Resource Development","T1586", "Compromise Accounts"),
    ("fraud",            "HIGH",   "TA0040", "Impact",             "T1657", "Financial Theft"),  # fallback
]


def map_to_mitre(threat_type: str) -> dict:
    threat_lower = threat_type.lower()

    for keyword, severity, tactic_id, tactic_name, tech_id, tech_name in MITRE_RULES:
        if keyword in threat_lower:
            return {
                "tactic_id":      tactic_id,
                "tactic_name":    tactic_name,
                "technique_id":   tech_id,
                "technique_name": tech_name,
                "severity":       severity,
                "mitre_url":      f"https://attack.mitre.org/techniques/{tech_id}/",
            }

    return {
        "tactic_id":      "TA0040",
        "tactic_name":    "Impact",
        "technique_id":   "T1657",
        "technique_name": "Financial Theft",
        "severity":       "LOW",
        "mitre_url":      "https://attack.mitre.org/techniques/T1657/",
    }


# --- Example usage ---
if __name__ == "__main__":
    test_cases = [
        "high_amount_transaction",
        "geo_anomaly_detected",
        "rapid_txn_burst",
        "account_takeover_attempt",
        "card_testing_pattern",
        "unknown_signal",
    ]
    for case in test_cases:
        result = map_to_mitre(case)
        print(f"{case:<30} → [{result['severity']}] {result['tactic_id']} / {result['technique_id']} - {result['technique_name']}")