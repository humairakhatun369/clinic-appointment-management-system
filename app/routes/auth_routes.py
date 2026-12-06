from flask import Blueprint, current_app, g, jsonify, request
from app.services.auth_service import require_auth, require_role

auth_bp = Blueprint("auth", __name__, url_prefix="/api")


@auth_bp.post("/auth/register")
def register_patient():
    payload = request.get_json(silent=True) or {}
    result = current_app.extensions["auth_service"].register_patient(payload)
    return jsonify(result), 201


@auth_bp.post("/auth/login")
def login():
    payload = request.get_json(silent=True) or {}
    result = current_app.extensions["auth_service"].login(
        payload.get("email", ""),
        payload.get("password", ""),
    )
    return jsonify(result), 200


@auth_bp.get("/auth/me")
@require_auth
def get_me():
    profile = current_app.extensions["auth_service"].get_profile(g.current_user["user_id"])
    return jsonify({"user": profile}), 200


@auth_bp.get("/patients/profile")
@require_role("patient")
def get_patient_profile():
    profile = current_app.extensions["auth_service"].get_profile(g.current_user["user_id"])
    return jsonify({"profile": profile}), 200


@auth_bp.put("/patients/profile")
@require_role("patient")
def update_patient_profile():
    payload = request.get_json(silent=True) or {}
    updated = current_app.extensions["auth_service"].update_patient_profile(
        g.current_user["user_id"], payload
    )
    return jsonify({"profile": updated, "message": "Profile updated successfully."}), 200
