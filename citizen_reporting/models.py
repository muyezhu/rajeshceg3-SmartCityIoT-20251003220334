"""Data models for the citizen reporting platform."""

from __future__ import annotations

import datetime
from dataclasses import dataclass, field
from typing import List, Optional


def _utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


@dataclass
class CitizenReport:
    """Represents a single citizen-submitted issue."""

    report_id: str
    reporter_name: str
    category: str
    description: str
    location: dict
    status: str = "OPEN"
    created_at: str = field(default_factory=_utc_now_iso)
    updated_at: str = field(default_factory=_utc_now_iso)
    assigned_department: Optional[str] = None
    attachments: List[str] = field(default_factory=list)

    def add_attachment(self, attachment_reference: str) -> None:
        self.attachments.append(attachment_reference)
        self.touch()

    def update_status(self, new_status: str) -> None:
        self.status = new_status
        self.touch()

    def assign(self, department: str) -> None:
        self.assigned_department = department
        self.touch()

    def touch(self) -> None:
        self.updated_at = _utc_now_iso()
