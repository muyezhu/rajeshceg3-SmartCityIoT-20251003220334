"""Flask blueprint exposing the citizen reporting functionality."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from flask import Blueprint, Flask, jsonify, request

from . import manager


citizen_api = Blueprint("citizen_reporting", __name__)


def _serialize_report(report) -> dict[str, Any]:
    return asdict(report)


@citizen_api.route("/reports", methods=["GET"])
def list_reports_endpoint():
    status = request.args.get("status")
    category = request.args.get("category")
    reports = manager.list_reports(status=status, category=category)
    return jsonify([_serialize_report(report) for report in reports])


@citizen_api.route("/reports", methods=["POST"])
def create_report_endpoint():
    payload = request.get_json() or {}
    required_fields = {"reporter_name", "category", "description", "location"}
    if not required_fields <= payload.keys():
        missing = required_fields - payload.keys()
        return jsonify({"error": f"Missing required fields: {', '.join(sorted(missing))}"}), 400

    try:
        report = manager.create_report(
            reporter_name=payload["reporter_name"],
            category=payload["category"],
            description=payload["description"],
            location=payload["location"],
            report_id=payload.get("report_id"),
        )
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    return jsonify(_serialize_report(report)), 201


@citizen_api.route("/reports/<string:report_id>", methods=["GET"])
def get_report_endpoint(report_id: str):
    report = manager.get_report(report_id)
    if not report:
        return jsonify({"error": "Report not found"}), 404
    return jsonify(_serialize_report(report))


@citizen_api.route("/reports/<string:report_id>/status", methods=["PUT"])
def update_report_status_endpoint(report_id: str):
    payload = request.get_json() or {}
    new_status = payload.get("status")
    if not new_status:
        return jsonify({"error": "Missing required field: status"}), 400

    report = manager.update_report_status(report_id, new_status)
    if not report:
        return jsonify({"error": "Report not found"}), 404
    return jsonify(_serialize_report(report))


@citizen_api.route("/reports/<string:report_id>/assign", methods=["PUT"])
def assign_report_endpoint(report_id: str):
    payload = request.get_json() or {}
    department = payload.get("department")
    if not department:
        return jsonify({"error": "Missing required field: department"}), 400

    report = manager.assign_report(report_id, department)
    if not report:
        return jsonify({"error": "Report not found"}), 404
    return jsonify(_serialize_report(report))


@citizen_api.route("/reports/<string:report_id>/attachments", methods=["POST"])
def add_attachment_endpoint(report_id: str):
    payload = request.get_json() or {}
    attachment_reference = payload.get("attachment")
    if not attachment_reference:
        return jsonify({"error": "Missing required field: attachment"}), 400

    report = manager.add_attachment(report_id, attachment_reference)
    if not report:
        return jsonify({"error": "Report not found"}), 404
    return jsonify(_serialize_report(report)), 201


def create_app() -> Flask:
    app = Flask(__name__)
    app.register_blueprint(citizen_api, url_prefix="/citizen")
    return app
