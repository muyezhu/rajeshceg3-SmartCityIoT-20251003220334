"""In-memory manager for citizen reports."""

from __future__ import annotations

import uuid
from typing import Dict, List, Optional

from .models import CitizenReport


_reports: Dict[str, CitizenReport] = {}


def _validate_location(location: dict) -> None:
    if not isinstance(location, dict):
        raise ValueError("Location must be a dictionary with latitude/longitude information.")
    if not location:
        raise ValueError("Location must include coordinates or an address reference.")


def create_report(
    reporter_name: str,
    category: str,
    description: str,
    location: dict,
    *,
    report_id: Optional[str] = None,
) -> CitizenReport:
    _validate_location(location)

    new_report_id = report_id or str(uuid.uuid4())
    if new_report_id in _reports:
        raise ValueError(f"Report with id '{new_report_id}' already exists.")

    report = CitizenReport(
        report_id=new_report_id,
        reporter_name=reporter_name,
        category=category,
        description=description,
        location=location,
    )
    _reports[new_report_id] = report
    return report


def get_report(report_id: str) -> Optional[CitizenReport]:
    return _reports.get(report_id)


def list_reports(*, status: Optional[str] = None, category: Optional[str] = None) -> List[CitizenReport]:
    reports = list(_reports.values())
    if status:
        reports = [report for report in reports if report.status == status]
    if category:
        reports = [report for report in reports if report.category == category]
    return reports


def update_report_status(report_id: str, new_status: str) -> Optional[CitizenReport]:
    report = get_report(report_id)
    if not report:
        return None
    report.update_status(new_status)
    return report


def assign_report(report_id: str, department: str) -> Optional[CitizenReport]:
    report = get_report(report_id)
    if not report:
        return None
    report.assign(department)
    return report


def add_attachment(report_id: str, attachment_reference: str) -> Optional[CitizenReport]:
    report = get_report(report_id)
    if not report:
        return None
    report.add_attachment(attachment_reference)
    return report


def clear_reports() -> None:
    _reports.clear()
