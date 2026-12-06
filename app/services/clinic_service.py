from datetime import datetime
from werkzeug.security import generate_password_hash
from app.exceptions import ConflictError, NotFoundError, ValidationError


class ClinicService:
    """Manages clinic departments, doctors, search/filtering, and doctor availability slots."""

    def __init__(self, dept_repo, doctor_repo, schedule_repo, user_repo):
        self.dept_repo = dept_repo
        self.doctor_repo = doctor_repo
        self.schedule_repo = schedule_repo
        self.user_repo = user_repo

    # --- Departments ---
    def list_departments(self) -> list[dict]:
        return self.dept_repo.list_departments()

    def create_department(self, name: str, description: str = "") -> dict:
        cleaned = (name or "").strip()
        if len(cleaned) < 2:
            raise ValidationError("Department name must be at least 2 characters.")
        if self.dept_repo.get_department_by_name(cleaned):
            raise ConflictError(f"Department '{cleaned}' already exists.")
        return self.dept_repo.create_department(cleaned, description)

    def update_department(self, dept_id: int, name: str, description: str = "") -> dict:
        dept = self.dept_repo.get_department_by_id(dept_id)
        if not dept:
            raise NotFoundError("Department not found.")
        cleaned = (name or "").strip()
        if len(cleaned) < 2:
            raise ValidationError("Department name must be at least 2 characters.")
        return self.dept_repo.update_department(dept_id, cleaned, description)

    def delete_department(self, dept_id: int) -> bool:
        dept = self.dept_repo.get_department_by_id(dept_id)
        if not dept:
            raise NotFoundError("Department not found.")
        try:
            return self.dept_repo.delete_department(dept_id)
        except Exception as exc:
            raise ConflictError("Cannot delete department with assigned doctors.") from exc

    # --- Doctors ---
    def list_doctors(
        self,
        search: str = "",
        department_id: int | None = None,
        specialization: str = "",
        available_only: bool = False,
    ) -> list[dict]:
        return self.doctor_repo.list_doctors(
            search=search,
            department_id=department_id,
            specialization=specialization,
            available_only=available_only,
        )

    def get_doctor(self, doctor_id: int) -> dict:
        doctor = self.doctor_repo.get_doctor_by_id(doctor_id)
        if not doctor:
            raise NotFoundError("Doctor not found.")
        return doctor

    def get_doctor_by_user(self, user_id: int) -> dict:
        doctor = self.doctor_repo.get_doctor_by_user_id(user_id)
        if not doctor:
            raise NotFoundError("Doctor profile not found.")
        return doctor

    def create_doctor(self, data: dict) -> dict:
        full_name = (data.get("full_name") or "").strip()
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or "Doctor@123"
        specialization = (data.get("specialization") or "").strip()
        department_id = data.get("department_id")

        if len(full_name) < 2:
            raise ValidationError("Doctor full name is required.")
        if not email or "@" not in email:
            raise ValidationError("Valid doctor email is required.")
        if self.user_repo.get_user_by_email(email):
            raise ConflictError("Email already registered.")
        if not department_id or not self.dept_repo.get_department_by_id(int(department_id)):
            raise ValidationError("Valid department_id is required.")
        if len(specialization) < 2:
            raise ValidationError("Specialization is required.")

        return self.doctor_repo.create_doctor(
            full_name=full_name,
            email=email,
            password_hash=generate_password_hash(password),
            phone=(data.get("phone") or "").strip(),
            department_id=int(department_id),
            specialization=specialization,
            qualification=(data.get("qualification") or "MBBS").strip(),
            experience_years=int(data.get("experience_years") or 1),
            consultation_fee=float(data.get("consultation_fee") or 500.0),
            bio=(data.get("bio") or "").strip(),
        )

    def update_doctor(self, doctor_id: int, data: dict) -> dict:
        if not self.doctor_repo.get_doctor_by_id(doctor_id):
            raise NotFoundError("Doctor not found.")
        return self.doctor_repo.update_doctor(doctor_id, data)

    # --- Schedules ---
    def list_doctor_slots(
        self,
        doctor_id: int,
        slot_date: str | None = None,
        open_only: bool = False,
    ) -> list[dict]:
        self.get_doctor(doctor_id)
        return self.schedule_repo.list_slots(doctor_id, slot_date=slot_date, open_only=open_only)

    def create_slot_for_doctor_user(
        self,
        doctor_user_id: int,
        slot_date: str,
        start_time: str,
        end_time: str,
    ) -> dict:
        doctor = self.get_doctor_by_user(doctor_user_id)
        if not slot_date or not start_time or not end_time:
            raise ValidationError("slot_date, start_time, and end_time are required.")
        try:
            datetime.strptime(slot_date.strip(), "%Y-%m-%d")
        except ValueError as exc:
            raise ValidationError("slot_date must follow YYYY-MM-DD format.") from exc
        try:
            t_start = datetime.strptime(start_time.strip(), "%H:%M")
            t_end = datetime.strptime(end_time.strip(), "%H:%M")
        except ValueError as exc:
            raise ValidationError("start_time and end_time must follow HH:MM format.") from exc
        if t_end <= t_start:
            raise ValidationError("end_time must be after start_time.")
        if self.schedule_repo.get_slot_by_doctor_time(doctor["id"], slot_date.strip(), start_time.strip()):
            raise ConflictError("A schedule slot already exists at this date and start time.")
        return self.schedule_repo.create_slot(doctor["id"], slot_date.strip(), start_time.strip(), end_time.strip())

    def delete_slot_for_doctor_user(self, doctor_user_id: int, slot_id: int) -> bool:
        doctor = self.get_doctor_by_user(doctor_user_id)
        slot = self.schedule_repo.get_slot_by_id(slot_id)
        if not slot or slot["doctor_id"] != doctor["id"]:
            raise NotFoundError("Schedule slot not found.")
        if slot["is_booked"]:
            raise ConflictError("Cannot delete a slot that is already booked.")
        return self.schedule_repo.delete_slot(slot_id)
