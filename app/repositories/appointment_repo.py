from app.patterns.singleton import DatabaseConnectionManager


class AppointmentRepository:
    """Data access for clinic appointments and conflict queries."""

    def __init__(self, db_manager: DatabaseConnectionManager):
        self.db_manager = db_manager

    _BASE_SELECT = """
        SELECT a.id, a.patient_id, a.doctor_id, a.schedule_id,
               a.appointment_date, a.start_time, a.end_time,
               a.appointment_type, a.fee_amount, a.status,
               a.reason, a.notes, a.created_at, a.updated_at,
               pu.id AS patient_user_id, pu.full_name AS patient_name, pu.email AS patient_email, pu.phone AS patient_phone,
               du.id AS doctor_user_id, du.full_name AS doctor_name, du.email AS doctor_email,
               d.specialization, dep.name AS department_name
        FROM appointments a
        JOIN patients p ON p.id = a.patient_id
        JOIN users pu ON pu.id = p.user_id
        JOIN doctors d ON d.id = a.doctor_id
        JOIN users du ON du.id = d.user_id
        JOIN departments dep ON dep.id = d.department_id
    """

    def has_doctor_conflict(self, doctor_id: int, appointment_date: str, start_time: str) -> bool:
        with self.db_manager.get_connection() as conn:
            row = conn.execute(
                """SELECT 1 FROM appointments
                   WHERE doctor_id = ? AND appointment_date = ? AND start_time = ? AND status != 'cancelled'
                   LIMIT 1""",
                (doctor_id, appointment_date, start_time),
            ).fetchone()
            return row is not None

    def has_patient_conflict(self, patient_id: int, appointment_date: str, start_time: str) -> bool:
        with self.db_manager.get_connection() as conn:
            row = conn.execute(
                """SELECT 1 FROM appointments
                   WHERE patient_id = ? AND appointment_date = ? AND start_time = ? AND status != 'cancelled'
                   LIMIT 1""",
                (patient_id, appointment_date, start_time),
            ).fetchone()
            return row is not None

    def create_appointment(
        self,
        patient_id: int,
        doctor_id: int,
        schedule_id: int,
        appointment_date: str,
        start_time: str,
        end_time: str,
        appointment_type: str,
        fee_amount: float,
        reason: str,
    ) -> dict:
        with self.db_manager.get_connection() as conn:
            cur = conn.execute(
                """UPDATE doctor_schedules
                   SET is_booked = 1
                   WHERE id = ? AND is_booked = 0 AND is_active = 1""",
                (schedule_id,),
            )
            if cur.rowcount == 0:
                conn.rollback()
                from app.exceptions import ConflictError
                raise ConflictError("This time slot is already booked.")

            appt_cur = conn.execute(
                """INSERT INTO appointments
                   (patient_id, doctor_id, schedule_id, appointment_date, start_time, end_time,
                    appointment_type, fee_amount, status, reason)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?)""",
                (
                    patient_id,
                    doctor_id,
                    schedule_id,
                    appointment_date,
                    start_time,
                    end_time,
                    appointment_type,
                    fee_amount,
                    reason,
                ),
            )
            conn.commit()
            return self.get_appointment_by_id(appt_cur.lastrowid)

    def get_appointment_by_id(self, appointment_id: int) -> dict | None:
        with self.db_manager.get_connection() as conn:
            row = conn.execute(self._BASE_SELECT + " WHERE a.id = ?", (appointment_id,)).fetchone()
            return dict(row) if row else None

    def list_appointments(
        self,
        patient_user_id: int | None = None,
        doctor_user_id: int | None = None,
        status: str | None = None,
    ) -> list[dict]:
        query = self._BASE_SELECT + " WHERE 1=1"
        params: list = []
        if patient_user_id is not None:
            query += " AND pu.id = ?"
            params.append(patient_user_id)
        if doctor_user_id is not None:
            query += " AND du.id = ?"
            params.append(doctor_user_id)
        if status and status.strip():
            query += " AND a.status = ?"
            params.append(status.strip().lower())
        query += " ORDER BY a.appointment_date DESC, a.start_time DESC, a.id DESC"
        with self.db_manager.get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def update_status(self, appointment_id: int, new_status: str, notes: str = "") -> dict | None:
        with self.db_manager.get_connection() as conn:
            conn.execute(
                """UPDATE appointments
                   SET status = ?, notes = ?, updated_at = datetime('now')
                   WHERE id = ?""",
                (new_status, notes, appointment_id),
            )
            conn.commit()
        return self.get_appointment_by_id(appointment_id)

    def update_status_and_release_slot(
        self,
        appointment_id: int,
        schedule_id: int,
        new_status: str,
        notes: str = "",
    ) -> dict | None:
        with self.db_manager.get_connection() as conn:
            conn.execute(
                """UPDATE appointments
                   SET status = ?, notes = ?, updated_at = datetime('now')
                   WHERE id = ?""",
                (new_status, notes, appointment_id),
            )
            conn.execute(
                "UPDATE doctor_schedules SET is_booked = 0 WHERE id = ?",
                (schedule_id,),
            )
            conn.commit()
        return self.get_appointment_by_id(appointment_id)

    def get_admin_stats(self) -> dict:
        with self.db_manager.get_connection() as conn:
            total_patients = conn.execute("SELECT COUNT(*) AS cnt FROM patients").fetchone()["cnt"]
            total_doctors = conn.execute("SELECT COUNT(*) AS cnt FROM doctors").fetchone()["cnt"]
            total_departments = conn.execute("SELECT COUNT(*) AS cnt FROM departments").fetchone()["cnt"]
            total_appointments = conn.execute("SELECT COUNT(*) AS cnt FROM appointments").fetchone()["cnt"]
            open_slots = conn.execute(
                "SELECT COUNT(*) AS cnt FROM doctor_schedules WHERE is_booked = 0 AND is_active = 1"
            ).fetchone()["cnt"]
            status_rows = conn.execute(
                "SELECT status, COUNT(*) AS cnt FROM appointments GROUP BY status"
            ).fetchall()
            by_status = {r["status"]: r["cnt"] for r in status_rows}
            return {
                "total_patients": total_patients,
                "total_doctors": total_doctors,
                "total_departments": total_departments,
                "total_appointments": total_appointments,
                "open_slots": open_slots,
                "status_breakdown": {
                    "pending": by_status.get("pending", 0),
                    "confirmed": by_status.get("confirmed", 0),
                    "completed": by_status.get("completed", 0),
                    "cancelled": by_status.get("cancelled", 0),
                },
            }
