"""End-to-end API integration tests covering all roles, Swagger, and RBAC."""

from unittest.mock import MagicMock
import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    mock_gateway = MagicMock()
    mock_gateway.send.return_value = True
    app = create_app(db_path=str(tmp_path / "integration.db"), seed=True, gateway=mock_gateway)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _login(client, email: str, password: str) -> str:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.get_json()["token"]


def test_health_and_swagger_endpoints(client):
    health = client.get("/api/health")
    assert health.status_code == 200
    data = health.get_json()
    assert data["status"] == "ok"
    assert data["database"] == "sqlite3"
    assert data["swagger_docs"] == "/apidocs"

    spec = client.get("/api/openapi.json")
    assert spec.status_code == 200
    spec_data = spec.get_json()
    assert spec_data["openapi"] == "3.0.3"
    assert "/api/appointments" in spec_data["paths"]

    ui = client.get("/apidocs/")
    assert ui.status_code == 200
    assert b"SwaggerUIBundle" in ui.data


def test_rbac_enforcement_across_roles(client):
    # Unauthenticated request rejected
    assert client.get("/api/appointments").status_code == 401

    patient_token = _login(client, "ayesha@clinic.com", "Patient@123")
    doctor_token = _login(client, "tariq@clinic.com", "Doctor@123")

    # Patient cannot access admin dashboard or create doctor schedules
    assert client.get(
        "/api/admin/dashboard",
        headers={"Authorization": f"Bearer {patient_token}"},
    ).status_code == 403
    assert client.post(
        "/api/schedules",
        json={"slot_date": "2026-12-22", "start_time": "10:00", "end_time": "10:30"},
        headers={"Authorization": f"Bearer {patient_token}"},
    ).status_code == 403

    # Doctor cannot create departments
    assert client.post(
        "/api/admin/departments",
        json={"name": "Oncology"},
        headers={"Authorization": f"Bearer {doctor_token}"},
    ).status_code == 403


def test_full_patient_doctor_admin_workflow(client):
    admin_token = _login(client, "admin@clinic.com", "Admin@123")
    doctor_token = _login(client, "tariq@clinic.com", "Doctor@123")
    patient_token = _login(client, "ayesha@clinic.com", "Patient@123")

    # 1. Admin creates a new department and checks stats
    dept_res = client.post(
        "/api/admin/departments",
        json={"name": "Orthopedics", "description": "Bone and joint care"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert dept_res.status_code == 201

    dash = client.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {admin_token}"})
    assert dash.status_code == 200
    assert dash.get_json()["stats"]["total_departments"] >= 5

    # 2. Doctor creates a fresh schedule slot
    slot_res = client.post(
        "/api/schedules",
        json={"slot_date": "2026-12-25", "start_time": "09:00", "end_time": "09:30"},
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert slot_res.status_code == 201
    slot_id = slot_res.get_json()["slot"]["id"]

    # 3. Patient searches Cardiology doctors and books the new slot
    search_res = client.get("/api/doctors?search=Tariq&available_only=true")
    assert search_res.status_code == 200
    doctor_id = search_res.get_json()["doctors"][0]["id"]

    book_res = client.post(
        "/api/appointments",
        json={
            "doctor_id": doctor_id,
            "schedule_id": slot_id,
            "appointment_type": "standard",
            "reason": "Chest tightness follow-up",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert book_res.status_code == 201
    appt_id = book_res.get_json()["appointment"]["id"]

    # 4. Double booking same slot returns 409 Conflict
    second_patient_token = _login(client, "rafiq@clinic.com", "Patient@123")
    conflict_res = client.post(
        "/api/appointments",
        json={
            "doctor_id": doctor_id,
            "schedule_id": slot_id,
            "appointment_type": "standard",
            "reason": "Routine check",
        },
        headers={"Authorization": f"Bearer {second_patient_token}"},
    )
    assert conflict_res.status_code == 409

    # 5. Doctor confirms and then completes the appointment with clinical notes
    confirm_res = client.patch(
        f"/api/appointments/{appt_id}/status",
        json={"status": "confirmed", "notes": "ECG scheduled"},
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert confirm_res.status_code == 200
    assert confirm_res.get_json()["appointment"]["status"] == "confirmed"

    complete_res = client.patch(
        f"/api/appointments/{appt_id}/status",
        json={"status": "completed", "notes": "Prescribed rest and follow-up in 1 month."},
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert complete_res.status_code == 200
    assert complete_res.get_json()["appointment"]["status"] == "completed"

    # 6. Patient checks notifications and marks all read
    notif_res = client.get("/api/notifications", headers={"Authorization": f"Bearer {patient_token}"})
    assert notif_res.status_code == 200
    assert notif_res.get_json()["unread_count"] >= 1

    read_all = client.patch("/api/notifications/read-all", headers={"Authorization": f"Bearer {patient_token}"})
    assert read_all.status_code == 200

    # 7. Patient updates profile
    prof_res = client.put(
        "/api/patients/profile",
        json={"address": "Talaimari, Rajshahi", "blood_group": "O+"},
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert prof_res.status_code == 200
    assert prof_res.get_json()["profile"]["address"] == "Talaimari, Rajshahi"


def test_extended_crud_filters_and_error_paths(client):
    admin_token = _login(client, "admin@clinic.com", "Admin@123")
    doctor_token = _login(client, "tariq@clinic.com", "Doctor@123")

    # Patient self-registration + profile GET + /api/auth/me
    reg_res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Sadia Akter",
            "email": "sadia@clinic.com",
            "password": "Password123",
            "phone": "01799999999",
            "blood_group": "A+",
        },
    )
    assert reg_res.status_code == 201
    new_patient_token = reg_res.get_json()["token"]
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {new_patient_token}"}).status_code == 200
    assert client.get("/api/patients/profile", headers={"Authorization": f"Bearer {new_patient_token}"}).status_code == 200

    # Department create, update, list, delete
    d_create = client.post(
        "/api/admin/departments",
        json={"name": "ENT", "description": "Ear, nose, throat"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert d_create.status_code == 201
    dept_id = d_create.get_json()["department"]["id"]

    d_upd = client.put(
        f"/api/admin/departments/{dept_id}",
        json={"name": "ENT & Head", "description": "Updated ENT scope"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert d_upd.status_code == 200
    assert client.get("/api/departments").status_code == 200

    # Admin creates doctor, updates doctor, lists patients
    doc_create = client.post(
        "/api/admin/doctors",
        json={
            "full_name": "Dr. Mahbub",
            "email": "mahbub@clinic.com",
            "department_id": dept_id,
            "specialization": "ENT Specialist",
            "consultation_fee": 650,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert doc_create.status_code == 201
    doc_id = doc_create.get_json()["doctor"]["id"]

    doc_upd = client.put(
        f"/api/admin/doctors/{doc_id}",
        json={"consultation_fee": 750, "is_available": 1},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert doc_upd.status_code == 200
    assert doc_upd.get_json()["doctor"]["consultation_fee"] == 750.0
    assert client.get("/api/admin/patients", headers={"Authorization": f"Bearer {admin_token}"}).status_code == 200

    # Doctor filter queries + single doctor + slot list + slot create/delete
    assert client.get(f"/api/doctors?department_id={dept_id}&specialization=ENT").status_code == 200
    assert client.get(f"/api/doctors/{doc_id}").status_code == 200
    assert client.get(f"/api/doctors/{doc_id}/slots?open_only=true").status_code == 200

    mine = client.get("/api/schedules/mine", headers={"Authorization": f"Bearer {doctor_token}"})
    assert mine.status_code == 200

    slot_new = client.post(
        "/api/schedules",
        json={"slot_date": "2026-12-28", "start_time": "16:00", "end_time": "16:30"},
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert slot_new.status_code == 201
    del_slot_id = slot_new.get_json()["slot"]["id"]
    assert client.delete(
        f"/api/schedules/{del_slot_id}",
        headers={"Authorization": f"Bearer {doctor_token}"},
    ).status_code == 200

    # Book, cancel via API, and mark single notification read
    slot_for_cancel = client.post(
        "/api/schedules",
        json={"slot_date": "2026-12-29", "start_time": "10:00", "end_time": "10:30"},
        headers={"Authorization": f"Bearer {doctor_token}"},
    ).get_json()["slot"]
    tariq_id = client.get("/api/doctors?search=Tariq").get_json()["doctors"][0]["id"]
    booked = client.post(
        "/api/appointments",
        json={"doctor_id": tariq_id, "schedule_id": slot_for_cancel["id"], "appointment_type": "urgent", "reason": "Acute chest discomfort"},
        headers={"Authorization": f"Bearer {new_patient_token}"},
    )
    assert booked.status_code == 201
    appt_id = booked.get_json()["appointment"]["id"]

    assert client.get("/api/appointments", headers={"Authorization": f"Bearer {new_patient_token}"}).status_code == 200
    assert client.get("/api/appointments?status=pending", headers={"Authorization": f"Bearer {doctor_token}"}).status_code == 200
    assert client.get("/api/appointments", headers={"Authorization": f"Bearer {admin_token}"}).status_code == 200

    cancel_res = client.patch(
        f"/api/appointments/{appt_id}/cancel",
        headers={"Authorization": f"Bearer {new_patient_token}"},
    )
    assert cancel_res.status_code == 200

    notifs = client.get("/api/notifications", headers={"Authorization": f"Bearer {new_patient_token}"}).get_json()["notifications"]
    assert len(notifs) >= 1
    assert client.patch(
        f"/api/notifications/{notifs[0]['id']}/read",
        headers={"Authorization": f"Bearer {new_patient_token}"},
    ).status_code == 200

    # Cannot delete department that still has doctors
    assert client.delete(f"/api/admin/departments/{dept_id}", headers={"Authorization": f"Bearer {admin_token}"}).status_code == 409

    # Delete empty department succeeds
    empty_dept = client.post(
        "/api/admin/departments",
        json={"name": "Temporary Dept"},
        headers={"Authorization": f"Bearer {admin_token}"},
    ).get_json()["department"]
    assert client.delete(f"/api/admin/departments/{empty_dept['id']}", headers={"Authorization": f"Bearer {admin_token}"}).status_code == 200

    # Frontend root HTML
    assert client.get("/").status_code == 200
