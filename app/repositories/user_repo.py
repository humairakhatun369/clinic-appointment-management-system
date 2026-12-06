from app.patterns.singleton import DatabaseConnectionManager


class UserRepository:
    """Data access for users and patient profiles."""

    def __init__(self, db_manager: DatabaseConnectionManager):
        self.db_manager = db_manager

    @staticmethod
    def _row_to_dict(row) -> dict | None:
        return dict(row) if row is not None else None

    def get_user_by_email(self, email: str) -> dict | None:
        with self.db_manager.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE LOWER(email) = LOWER(?)",
                (email.strip(),),
            ).fetchone()
            return self._row_to_dict(row)

    def get_user_by_id(self, user_id: int) -> dict | None:
        with self.db_manager.get_connection() as conn:
            row = conn.execute(
                "SELECT id, full_name, email, role, phone, is_active, created_at FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            return self._row_to_dict(row)

    def create_patient_user(
        self,
        full_name: str,
        email: str,
        password_hash: str,
        phone: str = "",
        date_of_birth: str = "",
        gender: str = "",
        blood_group: str = "",
        address: str = "",
        emergency_contact: str = "",
    ) -> dict:
        with self.db_manager.get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO users (full_name, email, password_hash, role, phone) VALUES (?, ?, ?, 'patient', ?)",
                (full_name.strip(), email.strip().lower(), password_hash, phone.strip()),
            )
            user_id = cur.lastrowid
            conn.execute(
                """INSERT INTO patients
                   (user_id, date_of_birth, gender, blood_group, address, emergency_contact)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, date_of_birth, gender, blood_group, address, emergency_contact),
            )
            conn.commit()
        return self.get_patient_by_user_id(user_id)

    def get_patient_by_user_id(self, user_id: int) -> dict | None:
        with self.db_manager.get_connection() as conn:
            row = conn.execute(
                """SELECT p.id, p.user_id, u.full_name, u.email, u.phone, u.role, u.is_active,
                          p.date_of_birth, p.gender, p.blood_group, p.address, p.emergency_contact, u.created_at
                   FROM patients p
                   JOIN users u ON u.id = p.user_id
                   WHERE p.user_id = ?""",
                (user_id,),
            ).fetchone()
            return self._row_to_dict(row)

    def update_patient_profile(self, user_id: int, data: dict) -> dict | None:
        with self.db_manager.get_connection() as conn:
            if "full_name" in data or "phone" in data:
                current = conn.execute("SELECT full_name, phone FROM users WHERE id = ?", (user_id,)).fetchone()
                if current:
                    conn.execute(
                        "UPDATE users SET full_name = ?, phone = ? WHERE id = ?",
                        (
                            data.get("full_name", current["full_name"]).strip(),
                            data.get("phone", current["phone"]).strip(),
                            user_id,
                        ),
                    )
            current_p = conn.execute("SELECT * FROM patients WHERE user_id = ?", (user_id,)).fetchone()
            if current_p:
                conn.execute(
                    """UPDATE patients
                       SET date_of_birth = ?, gender = ?, blood_group = ?, address = ?, emergency_contact = ?
                       WHERE user_id = ?""",
                    (
                        data.get("date_of_birth", current_p["date_of_birth"]),
                        data.get("gender", current_p["gender"]),
                        data.get("blood_group", current_p["blood_group"]),
                        data.get("address", current_p["address"]),
                        data.get("emergency_contact", current_p["emergency_contact"]),
                        user_id,
                    ),
                )
            conn.commit()
        return self.get_patient_by_user_id(user_id)

    def list_patients(self) -> list[dict]:
        with self.db_manager.get_connection() as conn:
            rows = conn.execute(
                """SELECT p.id, p.user_id, u.full_name, u.email, u.phone, u.is_active,
                          p.date_of_birth, p.gender, p.blood_group, p.address, u.created_at
                   FROM patients p
                   JOIN users u ON u.id = p.user_id
                   ORDER BY p.id DESC"""
            ).fetchall()
            return [dict(r) for r in rows]
