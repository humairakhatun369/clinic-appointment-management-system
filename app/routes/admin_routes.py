from flask import Blueprint, current_app, jsonify, request
from app.services.auth_service import require_role

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/dashboard")
@require_role("admin")
def get_admin_dashboard():
    stats = current_app.extensions["appointment_repo"].get_admin_stats()
    return jsonify({"stats": stats}), 200


@admin_bp.get("/patients")
@require_role("admin")
def list_patients():
    patients = current_app.extensions["user_repo"].list_patients()
    return jsonify({"patients": patients}), 200


@admin_bp.post("/departments")
@require_role("admin")
def create_department():
    payload = request.get_json(silent=True) or {}
    dept = current_app.extensions["clinic_service"].create_department(
        payload.get("name", ""),
        payload.get("description", ""),
    )
    return jsonify({"department": dept, "message": "Department created."}), 201


@admin_bp.put("/departments/<int:dept_id>")
@require_role("admin")
def update_department(dept_id: int):
    payload = request.get_json(silent=True) or {}
    dept = current_app.extensions["clinic_service"].update_department(
        dept_id,
        payload.get("name", ""),
        payload.get("description", ""),
    )
    return jsonify({"department": dept, "message": "Department updated."}), 200


@admin_bp.delete("/departments/<int:dept_id>")
@require_role("admin")
def delete_department(dept_id: int):
    current_app.extensions["clinic_service"].delete_department(dept_id)
    return jsonify({"message": "Department deleted."}), 200


@admin_bp.post("/doctors")
@require_role("admin")
def create_doctor():
    payload = request.get_json(silent=True) or {}
    doctor = current_app.extensions["clinic_service"].create_doctor(payload)
    return jsonify({"doctor": doctor, "message": "Doctor added successfully."}), 201


@admin_bp.put("/doctors/<int:doctor_id>")
@require_role("admin")
def update_doctor(doctor_id: int):
    payload = request.get_json(silent=True) or {}
    doctor = current_app.extensions["clinic_service"].update_doctor(doctor_id, payload)
    return jsonify({"doctor": doctor, "message": "Doctor updated successfully."}), 200
