from flask import Blueprint, current_app, g, jsonify, request
from app.exceptions import ValidationError
from app.services.auth_service import require_auth, require_role

appointment_bp = Blueprint("appointments", __name__, url_prefix="/api")


@appointment_bp.get("/appointments")
@require_auth
def list_appointments():
    repo = current_app.extensions["appointment_repo"]
    status = request.args.get("status")
    role = g.current_user["role"]
    user_id = g.current_user["user_id"]

    if role == "patient":
        items = repo.list_appointments(patient_user_id=user_id, status=status)
    elif role == "doctor":
        items = repo.list_appointments(doctor_user_id=user_id, status=status)
    else:
        items = repo.list_appointments(status=status)
    return jsonify({"appointments": items}), 200


@appointment_bp.post("/appointments")
@require_role("patient")
def book_appointment():
    payload = request.get_json(silent=True) or {}
    try:
        doctor_id = int(payload.get("doctor_id"))
        schedule_id = int(payload.get("schedule_id"))
    except (TypeError, ValueError) as exc:
        raise ValidationError("Valid integer doctor_id and schedule_id are required.") from exc

    appointment = current_app.extensions["booking_facade"].book_appointment(
        patient_user_id=g.current_user["user_id"],
        doctor_id=doctor_id,
        schedule_id=schedule_id,
        appointment_type=payload.get("appointment_type", "standard"),
        reason=payload.get("reason", ""),
    )
    return jsonify({"appointment": appointment, "message": "Appointment booked successfully."}), 201


@appointment_bp.patch("/appointments/<int:appointment_id>/cancel")
@require_auth
def cancel_appointment(appointment_id: int):
    updated = current_app.extensions["booking_facade"].cancel_appointment(
        actor_user_id=g.current_user["user_id"],
        actor_role=g.current_user["role"],
        appointment_id=appointment_id,
    )
    return jsonify({"appointment": updated, "message": "Appointment cancelled."}), 200


@appointment_bp.patch("/appointments/<int:appointment_id>/status")
@require_role("doctor", "admin")
def update_appointment_status(appointment_id: int):
    payload = request.get_json(silent=True) or {}
    updated = current_app.extensions["booking_facade"].update_status(
        actor_user_id=g.current_user["user_id"],
        actor_role=g.current_user["role"],
        appointment_id=appointment_id,
        new_status=payload.get("status", ""),
        notes=payload.get("notes", ""),
    )
    return jsonify({"appointment": updated, "message": "Appointment status updated."}), 200
