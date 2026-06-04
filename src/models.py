from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional


CATEGORIES = [
    "AML/BSA", "KYC/CDD", "Data Privacy", "Operational Risk",
    "Credit Risk", "Market Risk", "IT Security", "HR/Employment",
    "Sanctions/OFAC", "Regulatory Reporting", "Consumer Protection", "Other",
]

STATUS_OPTIONS = ["Active", "Under Review", "Expired", "Draft", "Archived"]

REVIEW_CYCLES = {
    "Annual": 365,
    "Semi-Annual": 180,
    "Quarterly": 90,
    "Monthly": 30,
    "Biennial": 730,
}


@dataclass
class Policy:
    policy_id: str
    title: str
    category: str
    owner: str
    effective_date: date
    next_review_date: date
    status: str
    description: str = ""
    regulatory_ref: str = ""
    version: str = "1.0"
    last_updated: Optional[date] = None

    def days_until_review(self) -> int:
        return (self.next_review_date - date.today()).days

    def is_overdue(self) -> bool:
        return self.next_review_date < date.today() and self.status == "Active"

    def is_expiring_soon(self, days: int = 30) -> bool:
        d = self.days_until_review()
        return 0 <= d <= days and self.status == "Active"

    def compliance_status(self) -> str:
        if self.status != "Active":
            return self.status
        if self.is_overdue():
            return "Overdue"
        if self.is_expiring_soon(30):
            return "Expiring Soon"
        return "Current"

    def to_dict(self) -> dict:
        return {
            "policy_id": self.policy_id,
            "title": self.title,
            "category": self.category,
            "owner": self.owner,
            "effective_date": self.effective_date.isoformat(),
            "next_review_date": self.next_review_date.isoformat(),
            "status": self.status,
            "description": self.description,
            "regulatory_ref": self.regulatory_ref,
            "version": self.version,
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
            "compliance_status": self.compliance_status(),
            "days_until_review": self.days_until_review(),
        }
