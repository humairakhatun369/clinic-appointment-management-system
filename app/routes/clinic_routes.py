from flask import Blueprint, current_app, g, jsonify, request
from app.services.auth_service import require_role

clinic_bp = Blueprint("clinic", __name__, url_prefix="/api")


@clinic_bp.get("/departments")
def list_departments():
    departments = current_app.extensions["clinic_service"].list_departments()
    return jsonify({"departments": departments}), 200


@clinic_bp.get("/doctors")
def list_doctors():
    search = request.args.get("search", "")
    dept_raw = request.args.get("department_id")
    department_id = int(dept_raw) if dept_raw and dept_raw.isdigit() else None
    specialization = request.args.get("specialization", "")
    available_only = request.args.get("available_only", "false").lower() == "true"

    doctors = current_app.extensions["clinic_service"].list_doctors(
        search=search,
        department_id=department_id,
        specialization=specialization,
        available_only=available_only,
    )
    return jsonify({"doctors": doctors}), 200


@clinic_bp.get("/doctors/<int:doctor_id>")
def get_doctor(doctor_id: int):
    doctor = current_app.extensions["clinic_service"].get_doctor(doctor_id)
    return jsonify({"doctor": doctor}), 200


@clinic_bp.get("/doctors/<int:doctor_id>/slots")
def list_doctor_slots(doctor_id: int):
    slot_date = request.args.get("date")
    open_only = request.args.get("open_only", "false").lower() == "true"
    slots = current_app.extensions["clinic_service"].list_doctor_slots(
        doctor_id, slot_date=slot_date, open_only=open_only
    )
    return jsonify({"slots": slots}), 200


@clinic_bp.get("/schedules/mine")
@require_role("doctor")
def list_my_slots():
    clinic_svc = current_app.extensions["clinic_service"]
    doctor = clinic_svc.get_doctor_by_user(g.current_user["user_id"])
    slots = clinic_svc.list_doctor_slots(doctor["id"])
    return jsonify({"doctor": doctor, "slots": slots}), 200


@clinic_bp.post("/schedules")
@require_role("doctor")
def create_schedule_slot():
    payload = request.get_json(silent=True) or {}
    slot = current_app.extensions["clinic_service"].create_slot_for_doctor_user(
        doctor_user_id=g.current_user["user_id"],
        slot_date=payload.get("slot_date", ""),
        start_time=payload.get("start_time", ""),
        end_time=payload.get("end_time", ""),
    )
    return jsonify({"slot": slot, "message": "Time slot created successfully."}), 201


@clinic_bp.delete("/schedules/<int:slot_id>")
@require_role("doctor")
def delete_schedule_slot(slot_id: int):
    current_app.extensions["clinic_service"].delete_slot_for_doctor_user(
        g.current_user["user_id"], slot_id
    )
    return jsonify({"message": "Time slot deleted."}), 200
