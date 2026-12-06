from werkzeug.security import generate_password_hash
from app.patterns.singleton import DatabaseConnectionManager

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('patient', 'doctor', 'admin')),
    phone TEXT DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    date_of_birth TEXT DEFAULT '',
    gender TEXT DEFAULT '',
    blood_group TEXT DEFAULT '',
    address TEXT DEFAULT '',
    emergency_contact TEXT DEFAULT '',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    department_id INTEGER NOT NULL,
    specialization TEXT NOT NULL,
    qualification TEXT DEFAULT 'MBBS',
    experience_years INTEGER NOT NULL DEFAULT 1,
    consultation_fee REAL NOT NULL DEFAULT 500.0,
    bio TEXT DEFAULT '',
    is_available INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS doctor_schedules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor_id INTEGER NOT NULL,
    slot_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    is_booked INTEGER NOT NULL DEFAULT 0,
    is_active INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE,
    UNIQUE(doctor_id, slot_date, start_time)
);

CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    doctor_id INTEGER NOT NULL,
    schedule_id INTEGER NOT NULL,
    appointment_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    appointment_type TEXT NOT NULL DEFAULT 'standard' CHECK(appointment_type IN ('standard', 'urgent')),
    fee_amount REAL NOT NULL DEFAULT 500.0,
    status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'confirmed', 'completed', 'cancelled')),
    reason TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE,
    FOREIGN KEY (schedule_id) REFERENCES doctor_schedules(id) ON DELETE CASCADE
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_active_doctor_slot
ON appointments(doctor_id, appointment_date, start_time)
WHERE status != 'cancelled';

CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_active_patient_slot
ON appointments(patient_id, appointment_date, start_time)
WHERE status != 'cancelled';

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    notification_type TEXT NOT NULL DEFAULT 'info',
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
"""


def init_db(db_manager: DatabaseConnectionManager) -> None:
    """Create database tables and indexes if they do not exist."""
    with db_manager.get_connection() as conn:
        conn.executescript(SCHEMA_SQL)
        conn.commit()


def seed_demo_data(db_manager: DatabaseConnectionManager) -> None:
    """Populate realistic clinic data once on an empty database."""
    with db_manager.get_connection() as conn:
        existing_users = conn.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"]
        if existing_users > 0:
            return

        # 1. Seed Departments
        departments = [
            ("Cardiology", "Heart and cardiovascular consultation and diagnostics."),
            ("Dermatology", "Skin, hair, and allergy care."),
            ("Neurology", "Brain, spine, and nervous system specialists."),
            ("Pediatrics", "Child and adolescent healthcare."),
        ]
        conn.executemany(
            "INSERT INTO departments (name, description) VALUES (?, ?)",
            departments,
        )
        dept_rows = {
            row["name"]: row["id"]
            for row in conn.execute("SELECT id, name FROM departments").fetchall()
        }

        # 2. Seed Admin
        conn.execute(
            "INSERT INTO users (full_name, email, password_hash, role, phone) VALUES (?, ?, ?, ?, ?)",
            ("System Admin", "admin@clinic.com", generate_password_hash("Admin@123"), "admin", "+8801700000001"),
        )

        # 3. Seed Doctors
        doctors_seed = [
            ("Dr. Tariq Hasan", "tariq@clinic.com", "Doctor@123", "+8801700000010", "Cardiology", "Interventional Cardiologist", "MBBS, MD (Cardiology)", 11, 800.0, "Senior heart specialist with 11+ years clinical experience."),
            ("Dr. Nusrat Jahan", "nusrat@clinic.com", "Doctor@123", "+8801700000011", "Dermatology", "Clinical Dermatologist", "MBBS, DDV", 8, 600.0, "Specialist in eczema, acne, and dermatological procedures."),
            ("Dr. Kamal Uddin", "kamal@clinic.com", "Doctor@123", "+8801700000012", "Neurology", "Consultant Neurologist", "MBBS, FCPS (Medicine)", 14, 1000.0, "Focuses on migraine, stroke recovery, and nerve disorders."),
            ("Dr. Farhana Yasmin", "farhana@clinic.com", "Doctor@123", "+8801700000013", "Pediatrics", "Pediatrician", "MBBS, DCH", 7, 500.0, "Dedicated child immunization and pediatric wellness care."),
        ]
        doctor_ids = []
        for full_name, email, pwd, phone, dept_name, spec, qual, exp, fee, bio in doctors_seed:
            cur = conn.execute(
                "INSERT INTO users (full_name, email, password_hash, role, phone) VALUES (?, ?, ?, 'doctor', ?)",
                (full_name, email, generate_password_hash(pwd), phone),
            )
            user_id = cur.lastrowid
            doc_cur = conn.execute(
                """INSERT INTO doctors
                   (user_id, department_id, specialization, qualification, experience_years, consultation_fee, bio)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (user_id, dept_rows[dept_name], spec, qual, exp, fee, bio),
            )
            doctor_ids.append(doc_cur.lastrowid)

        # 4. Seed Patients
        patients_seed = [
            ("Ayesha Rahman", "ayesha@clinic.com", "Patient@123", "+8801700000100", "1999-05-14", "Female", "O+", "Rajshahi, Bangladesh", "+8801700000900"),
            ("Rafiq Islam", "rafiq@clinic.com", "Patient@123", "+8801700000101", "1995-11-22", "Male", "B+", "Dhaka, Bangladesh", "+8801700000901"),
        ]
        patient_ids = []
        patient_user_ids = []
        for full_name, email, pwd, phone, dob, gender, bg, addr, emerg in patients_seed:
            cur = conn.execute(
                "INSERT INTO users (full_name, email, password_hash, role, phone) VALUES (?, ?, ?, 'patient', ?)",
                (full_name, email, generate_password_hash(pwd), phone),
            )
            u_id = cur.lastrowid
            p_cur = conn.execute(
                """INSERT INTO patients
                   (user_id, date_of_birth, gender, blood_group, address, emergency_contact)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (u_id, dob, gender, bg, addr, emerg),
            )
            patient_ids.append(p_cur.lastrowid)
            patient_user_ids.append(u_id)

        # 5. Seed Future Schedules (relative to fixed upcoming dates in 2026-12)
        slots = [
            (doctor_ids[0], "2026-12-10", "09:00", "09:30", 1),
            (doctor_ids[0], "2026-12-10", "09:30", "10:00", 0),
            (doctor_ids[0], "2026-12-10", "10:00", "10:30", 0),
            (doctor_ids[0], "2026-12-11", "11:00", "11:30", 0),
            (doctor_ids[1], "2026-12-10", "10:00", "10:30", 0),
            (doctor_ids[1], "2026-12-10", "11:00", "11:30", 0),
            (doctor_ids[2], "2026-12-11", "14:00", "14:30", 0),
            (doctor_ids[2], "2026-12-12", "15:00", "15:30", 0),
            (doctor_ids[3], "2026-12-10", "16:00", "16:30", 0),
            (doctor_ids[3], "2026-12-12", "10:30", "11:00", 0),
        ]
        conn.executemany(
            "INSERT INTO doctor_schedules (doctor_id, slot_date, start_time, end_time, is_booked) VALUES (?, ?, ?, ?, ?)",
            slots,
        )

        # 6. Seed 1 Sample Confirmed Appointment + 1 Welcome Notification
        first_slot = conn.execute(
            "SELECT id, doctor_id, slot_date, start_time, end_time FROM doctor_schedules WHERE is_booked = 1 LIMIT 1"
        ).fetchone()
        if first_slot:
            conn.execute(
                """INSERT INTO appointments
                   (patient_id, doctor_id, schedule_id, appointment_date, start_time, end_time,
                    appointment_type, fee_amount, status, reason, notes)
                   VALUES (?, ?, ?, ?, ?, ?, 'standard', 800.0, 'confirmed', ?, ?)""",
                (
                    patient_ids[0],
                    first_slot["doctor_id"],
                    first_slot["id"],
                    first_slot["slot_date"],
                    first_slot["start_time"],
                    first_slot["end_time"],
                    "Annual cardiac wellness screening",
                    "Please bring previous ECG report.",
                ),
            )
            conn.execute(
                """INSERT INTO notifications (user_id, title, message, notification_type)
                   VALUES (?, ?, ?, 'booking')""",
                (
                    patient_user_ids[0],
                    "Appointment Confirmed",
                    f"Your appointment with Dr. Tariq Hasan on {first_slot['slot_date']} at {first_slot['start_time']} is confirmed.",
                ),
            )
        conn.commit()
