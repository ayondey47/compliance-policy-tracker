from datetime import date, timedelta
from pathlib import Path

from src.database import init_db, insert_policy, policy_id_exists
from src.models import Policy

SAMPLE_POLICIES = [
    Policy("POL-001", "AML Program Policy", "AML/BSA", "Compliance Officer",
           date(2023, 1, 1), date(2025, 12, 31), "Active",
           "Core AML program policy covering transaction monitoring and SAR filing.",
           "BSA 31 CFR 1020", "3.2"),
    Policy("POL-002", "KYC/CDD Customer Onboarding", "KYC/CDD", "Head of Compliance",
           date(2023, 6, 1), date(2024, 12, 31), "Active",
           "Know Your Customer procedures for individual and corporate onboarding.",
           "FinCEN CDD Rule", "2.1"),
    Policy("POL-003", "GDPR Data Privacy Policy", "Data Privacy", "Data Protection Officer",
           date(2022, 5, 25), date(2025, 5, 25), "Active",
           "Personal data processing and protection in accordance with GDPR.", "GDPR Art. 5", "2.4"),
    Policy("POL-004", "OFAC Sanctions Screening", "Sanctions/OFAC", "Compliance Officer",
           date(2023, 3, 1), date(2025, 6, 30), "Active",
           "Sanctions screening procedures for customers and transactions.", "OFAC SDN", "1.8"),
    Policy("POL-005", "Credit Risk Management Policy", "Credit Risk", "Chief Risk Officer",
           date(2022, 1, 1), date(2024, 6, 30), "Active",
           "Framework for credit risk assessment, approval, and monitoring.", "Basel III", "4.0"),
    Policy("POL-006", "IT Security Policy", "IT Security", "CISO",
           date(2023, 9, 1), date(2026, 9, 1), "Active",
           "Information security controls, access management, and incident response.", "ISO 27001", "2.0"),
    Policy("POL-007", "Regulatory Reporting Procedures", "Regulatory Reporting", "Finance Director",
           date(2024, 1, 1), date(2025, 7, 15), "Active",
           "Procedures for submitting regulatory reports to SEC, FINRA, and FRB.", "12 CFR 208", "1.5"),
    Policy("POL-008", "Employee Code of Conduct", "HR/Employment", "HR Director",
           date(2021, 1, 1), date(2024, 1, 1), "Active",
           "Workplace conduct, conflicts of interest, and ethics guidelines.", "Internal", "5.0"),
    Policy("POL-009", "Consumer Protection Policy", "Consumer Protection", "Head of Retail",
           date(2023, 7, 1), date(2025, 7, 1), "Active",
           "Fair lending, UDAAP compliance, and consumer complaint procedures.",
           "Reg Z / UDAAP", "1.3"),
    Policy("POL-010", "Operational Risk Framework", "Operational Risk", "Chief Risk Officer",
           date(2022, 6, 1), date(2025, 6, 1), "Active",
           "Operational risk identification, assessment, and controls.", "Basel III Op Risk", "3.0"),
    Policy("POL-011", "Market Risk Policy", "Market Risk", "Chief Risk Officer",
           date(2023, 1, 1), date(2026, 1, 1), "Active",
           "Market risk limits, VaR methodology, and stress testing.", "Basel III MR", "2.2"),
    Policy("POL-012", "Whistleblower Policy", "HR/Employment", "General Counsel",
           date(2020, 3, 1), date(2024, 3, 1), "Expired",
           "Procedures for reporting suspected violations confidentially.", "SOX Sec. 301", "2.0"),
]


def seed_sample_data(db_path: Path = Path("data/policies.db")) -> int:
    init_db(db_path)
    added = 0
    for policy in SAMPLE_POLICIES:
        if not policy_id_exists(policy.policy_id, db_path):
            insert_policy(policy, db_path)
            added += 1
    return added
