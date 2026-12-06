from app.patterns.singleton import DatabaseConnectionManager


class DepartmentRepository:
    """Data access for clinic departments."""

    def __init__(self, db_manager: DatabaseConnectionManager):
        self.db_manager = db_manager

    def list_departments(self) -> list[dict]:
        with self.db_manager.get_connection() as conn:
            rows = conn.execute(
                """SELECT d.id, d.name, d.description, d.created_at,
                          COUNT(doc.id) AS doctor_count
                   FROM departments d
                   LEFT JOIN doctors doc ON doc.department_id = d.id
                   GROUP BY d.id
                   ORDER BY d.name ASC"""
            ).fetchall()
            return [dict(r) for r in rows]

    def get_department_by_id(self, dept_id: int) -> dict | None:
        with self.db_manager.get_connection() as conn:
            row = conn.execute("SELECT * FROM departments WHERE id = ?", (dept_id,)).fetchone()
            return dict(row) if row else None

    def get_department_by_name(self, name: str) -> dict | None:
        with self.db_manager.get_connection() as conn:
            row = conn.execute("SELECT * FROM departments WHERE LOWER(name) = LOWER(?)", (name.strip(),)).fetchone()
            return dict(row) if row else None

    def create_department(self, name: str, description: str = "") -> dict:
        with self.db_manager.get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO departments (name, description) VALUES (?, ?)",
                (name.strip(), description.strip()),
            )
            conn.commit()
            return self.get_department_by_id(cur.lastrowid)

    def update_department(self, dept_id: int, name: str, description: str) -> dict | None:
        with self.db_manager.get_connection() as conn:
            conn.execute(
                "UPDATE departments SET name = ?, description = ? WHERE id = ?",
                (name.strip(), description.strip(), dept_id),
            )
            conn.commit()
        return self.get_department_by_id(dept_id)

    def delete_department(self, dept_id: int) -> bool:
        with self.db_manager.get_connection() as conn:
            cur = conn.execute("DELETE FROM departments WHERE id = ?", (dept_id,))
            conn.commit()
            return cur.rowcount > 0


class DoctorRepository:
    """Data access for doctor profiles and directory search."""

    def __init__(self, db_manager: DatabaseConnectionManager):
        self.db_manager = db_manager

    _BASE_SELECT = """
        SELECT d.id, d.user_id, u.full_name, u.email, u.phone, u.is_active,
               d.department_id, dep.name AS department_name,
               d.specialization, d.qualification, d.experience_years,
               d.consultation_fee, d.bio, d.is_available
        FROM doctors d
        JOIN users u ON u.id = d.user_id
        JOIN departments dep ON dep.id = d.department_id
    """

    def list_doctors(
        self,
        search: str = "",
        department_id: int | None = None,
        specialization: str = "",
        available_only: bool = False,
    ) -> list[dict]:
        query = self._BASE_SELECT + " WHERE 1=1"
        params: list = []

        if search and search.strip():
            term = f"%{search.strip()}%"
            query += " AND (u.full_name LIKE ? OR d.specialization LIKE ? OR dep.name LIKE ?)"
            params.extend([term, term, term])
        if department_id is not None:
            query += " AND d.department_id = ?"
            params.append(department_id)
        if specialization and specialization.strip():
            query += " AND LOWER(d.specialization) LIKE LOWER(?)"
            params.append(f"%{specialization.strip()}%")
        if available_only:
            query += " AND d.is_available = 1 AND u.is_active = 1"

        query += " ORDER BY u.full_name ASC"
        with self.db_manager.get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def get_doctor_by_id(self, doctor_id: int) -> dict | None:
        with self.db_manager.get_connection() as conn:
            row = conn.execute(self._BASE_SELECT + " WHERE d.id = ?", (doctor_id,)).fetchone()
            return dict(row) if row else None

    def get_doctor_by_user_id(self, user_id: int) -> dict | None:
        with self.db_manager.get_connection() as conn:
            row = conn.execute(self._BASE_SELECT + " WHERE d.user_id = ?", (user_id,)).fetchone()
            return dict(row) if row else None

    def create_doctor(
        self,
        full_name: str,
        email: str,
        password_hash: str,
        phone: str,
        department_id: int,
        specialization: str,
        qualification: str,
        experience_years: int,
        consultation_fee: float,
        bio: str = "",
    ) -> dict:
        with self.db_manager.get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO users (full_name, email, password_hash, role, phone) VALUES (?, ?, ?, 'doctor', ?)",
                (full_name.strip(), email.strip().lower(), password_hash, phone.strip()),
            )
            user_id = cur.lastrowid
            doc_cur = conn.execute(
                """INSERT INTO doctors
                   (user_id, department_id, specialization, qualification, experience_years, consultation_fee, bio)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    user_id,
                    department_id,
                    specialization.strip(),
                    qualification.strip(),
                    int(experience_years),
                    float(consultation_fee),
                    bio.strip(),
                ),
            )
            conn.commit()
            return self.get_doctor_by_id(doc_cur.lastrowid)

    def update_doctor(self, doctor_id: int, data: dict) -> dict | None:
        doctor = self.get_doctor_by_id(doctor_id)
        if not doctor:
            return None
        with self.db_manager.get_connection() as conn:
            conn.execute(
                "UPDATE users SET full_name = ?, phone = ?, is_active = ? WHERE id = ?",
                (
                    data.get("full_name", doctor["full_name"]).strip(),
                    data.get("phone", doctor["phone"]).strip(),
                    int(data.get("is_active", doctor["is_active"])),
                    doctor["user_id"],
                ),
            )
            conn.execute(
                """UPDATE doctors
                   SET department_id = ?, specialization = ?, qualification = ?,
                       experience_years = ?, consultation_fee = ?, bio = ?, is_available = ?
                   WHERE id = ?""",
                (
                    int(data.get("department_id", doctor["department_id"])),
                    data.get("specialization", doctor["specialization"]).strip(),
                    data.get("qualification", doctor["qualification"]).strip(),
                    int(data.get("experience_years", doctor["experience_years"])),
                    float(data.get("consultation_fee", doctor["consultation_fee"])),
                    data.get("bio", doctor["bio"]).strip(),
                    int(data.get("is_available", doctor["is_available"])),
                    doctor_id,
                ),
            )
            conn.commit()
        return self.get_doctor_by_id(doctor_id)


class ScheduleRepository:
    """Data access for doctor availability slots."""

    def __init__(self, db_manager: DatabaseConnectionManager):
        self.db_manager = db_manager

    def list_slots(
        self,
        doctor_id: int,
        slot_date: str | None = None,
        open_only: bool = False,
    ) -> list[dict]:
        query = "SELECT * FROM doctor_schedules WHERE doctor_id = ? AND is_active = 1"
        params: list = [doctor_id]
        if slot_date:
            query += " AND slot_date = ?"
            params.append(slot_date)
        if open_only:
            query += " AND is_booked = 0"
        query += " ORDER BY slot_date ASC, start_time ASC"
        with self.db_manager.get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def get_slot_by_id(self, slot_id: int) -> dict | None:
        with self.db_manager.get_connection() as conn:
            row = conn.execute("SELECT * FROM doctor_schedules WHERE id = ?", (slot_id,)).fetchone()
            return dict(row) if row else None

    def get_slot_by_doctor_time(self, doctor_id: int, slot_date: str, start_time: str) -> dict | None:
        with self.db_manager.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM doctor_schedules WHERE doctor_id = ? AND slot_date = ? AND start_time = ?",
                (doctor_id, slot_date, start_time),
            ).fetchone()
            return dict(row) if row else None

    def create_slot(self, doctor_id: int, slot_date: str, start_time: str, end_time: str) -> dict:
        with self.db_manager.get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO doctor_schedules (doctor_id, slot_date, start_time, end_time)
                   VALUES (?, ?, ?, ?)""",
                (doctor_id, slot_date, start_time, end_time),
            )
            conn.commit()
            return self.get_slot_by_id(cur.lastrowid)

    def delete_slot(self, slot_id: int) -> bool:
        with self.db_manager.get_connection() as conn:
            cur = conn.execute(
                "DELETE FROM doctor_schedules WHERE id = ? AND is_booked = 0",
                (slot_id,),
            )
            conn.commit()
            return cur.rowcount > 0
