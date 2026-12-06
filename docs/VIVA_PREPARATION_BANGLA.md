# সহজ বাংলা প্রজেক্ট গাইড ও ভাইভা প্রস্তুতি (CSE 3206 Capstone)
## Clinic Appointment Management System (CAMS)

এই গাইডটি তৈরি করা হয়েছে যেন তুমি **প্রতিটি ফাইল, ডিজাইন প্যাটার্ন, ডেটাবেস লজিক, টেস্ট, Git কনফ্লিক্ট এবং Swagger** সহজ বাংলায় বুঝে ৫ মিনিটের ভাইভা ও লাইভ ডেমোতে আত্মবিশ্বাসের সাথে উত্তর দিতে পারো।

---

## ১. প্রজেক্টটি কী এবং কেন তৈরি করা হয়েছে?
**Clinic Appointment Management System (CAMS)** হলো একটি ওয়েব-ভিত্তিক ক্লিনিক অ্যাপয়েন্টমেন্ট ম্যানেজমেন্ট সিস্টেম। এখানে ৩ ধরনের ইউজার কাজ করে:
1. **Patient (রোগী):** ডাক্তার খুঁজতে পারে, খালি স্লট দেখে অ্যাপয়েন্টমেন্ট বুক করতে পারে, বাতিল (cancel) করতে পারে, হিস্ট্রি ও নোটিফিকেশন দেখতে পারে এবং প্রোফাইল আপডেট করতে পারে।
2. **Doctor (ডাক্তার):** নিজের সময়ের স্লট (schedule) তৈরি ও ডিলিট করতে পারে, রোগীর বুকিং Confirm/Complete/Cancel করতে পারে এবং ক্লিনিক্যাল নোট লিখতে পারে।
3. **Admin (অ্যাডমিন):** ডিপার্টমেন্ট ও ডাক্তার যোগ/আপডেট করতে পারে, রোগীদের তালিকা ও পুরো ক্লিনিকের ড্যাশবোর্ড KPI দেখতে পারে।

**মূল সমস্যা যা এটি সমাধান করে:** একই ডাক্তারের একই সময়ে দুজন রোগীর **Double Booking** এবং একই রোগীর একই সময়ে **Duplicate Booking** হওয়া সম্পূর্ণভাবে বন্ধ করা।

---

## ২. টেকনোলজি স্ট্যাক (কোনটা কেন নেওয়া হয়েছে?)
- **Backend:** Python + **Flask** — হালকা, সহজ, এবং REST API বানানোর জন্য খুব পরিষ্কার।
- **Database:** **SQLite 3** — আলাদা ডেটাবেস সার্ভার ইনস্টল না করেই এক ফাইলে (`instance/clinic.db`) ডেটা স্থায়ীভাবে (persistent) থাকে।
- **Authentication:** **JWT (JSON Web Token)** + `werkzeug.security` (PBKDF2-SHA256 পাসওয়ার্ড হ্যাশিং)।
- **Frontend:** **HTML5 + CSS3 + Vanilla JavaScript** — কোনো ভারী বিল্ড টুল ছাড়াই সরাসরি Flask থেকে চলে, তাই বোঝা ও ব্যাখ্যা করা সহজ।
- **Self-Directed Tool:** **Swagger / OpenAPI 3.0** (`docs/openapi.yaml` + `/apidocs/`)।

---

## ৩. কোডের ফোল্ডার স্ট্রাকচার এবং কোন ফাইলে কী আছে?
1. `app/patterns/` — এখানে ৪টি Design Pattern রাখা হয়েছে:
   - `singleton.py`: `DatabaseConnectionManager`
   - `strategy.py`: `AppointmentStrategy`, `StandardConsultationStrategy`, `UrgentConsultationStrategy`
   - `factory.py`: `NotificationFactory`, `NotificationGateway`
   - `facade.py`: `AppointmentBookingFacade`
2. `app/repositories/` — ডেটাবেস থেকে ডেটা আনা-নেওয়ার SQL কোড (`user_repo.py`, `clinic_repo.py`, `appointment_repo.py`, `notification_repo.py`)।
3. `app/services/` — বিজনেস লজিক ও ভ্যালিডেশন (`auth_service.py`, `clinic_service.py`, `notification_service.py`)।
4. `app/routes/` — API Endpoint গুলো (`auth_routes.py`, `clinic_routes.py`, `appointment_routes.py`, `admin_routes.py`, `notification_routes.py`, `docs_routes.py`)।
5. `frontend/` — ইউজার ইন্টারফেস (`index.html`, `css/styles.css`, `js/api.js`, `js/patient.js`, `js/doctor.js`, `js/admin.js`, `js/app.js`)।
6. `tests/` — TDD ইউনিট টেস্ট, মক টেস্ট, API ইন্টিগ্রেশন টেস্ট ও Selenium টেস্ট।

---

## ৪. কীভাবে ৪টি ডিজাইন প্যাটার্ন কাজ করে? (ভাইভার জন্য খুবই গুরুত্বপূর্ণ!)

### (ক) Singleton Pattern — `DatabaseConnectionManager` (`app/patterns/singleton.py`)
- **কেন দরকার?** পুরো অ্যাপে ৬টি Repository আছে। সবাই যদি আলাদা আলাদাভাবে ডেটাবেস কনফিগার করত বা `PRAGMA foreign_keys = ON` দিতে ভুলে যেত, তাহলে ডেটা নষ্ট হতো। Singleton নিশ্চিত করে যে পুরো অ্যাপে ডেটাবেস ম্যানেজারের **একটিমাত্র instance** থাকবে (`_lock` দিয়ে thread-safe করা)।
- **Rejected Alternative:** গ্লোবাল ভ্যারিয়েবল হিসেবে raw `sqlite3.connect()` ব্যবহার করা — কারণ এতে thread-safety ও টেস্টের সময় আলাদা temp DB সেট করা কঠিন হয়।

### (খ) Factory Method Pattern — `NotificationFactory` (`app/patterns/factory.py`)
- **কেন দরকার?** বুকিং, ক্যানসেল, বা স্ট্যাটাস আপডেটের সময় আলাদা আলাদা শিরোনাম ও মেসেজ তৈরি করতে হয়। `NotificationFactory.create_notification(event_type, user_id, context)` ইভেন্ট অনুযায়ী সঠিক নোটিফিকেশন অবজেক্ট তৈরি করে দেয়।
- **Rejected Alternative:** সার্ভিস কোডের ভেতর বারবার ডিকশনারি বা স্ট্রিং লিখে মেসেজ বানানো (Open/Closed Principle ভঙ্গ করে)।

### (গ) Strategy Pattern — `AppointmentStrategy` (`app/patterns/strategy.py`)
- **কেন দরকার?** `standard` অ্যাপয়েন্টমেন্টে সাধারণ ফি লাগে, কিন্তু `urgent` অ্যাপয়েন্টমেন্টে **৫০% বেশি ফি** লাগে এবং কমপক্ষে ৫ অক্ষরের কারণ (reason) লিখতে হয়। ভবিষ্যতে `follow_up` টাইপ যোগ করলেও শুধু নতুন Strategy ক্লাস বানালেই হবে।
- **Rejected Alternative:** `Facade`-এর ভেতর বড় `if/elif` শর্ত লেখা।

### (ঘ) Facade Pattern — `AppointmentBookingFacade` (`app/patterns/facade.py`)
- **কেন দরকার?** একটি অ্যাপয়েন্টমেন্ট বুক করতে হলে ৫টি কাজ করতে হয়: (১) Patient খোঁজা, (২) Doctor চেক, (৩) Slot খালি আছে কিনা দেখা, (৪) Double/Duplicate booking চেক করে ডেটাবেসে সেভ করা, (৫) Patient ও Doctor-কে নোটিফিকেশন পাঠানো। Route ফাইলকে এই জটিলতা থেকে বাঁচাতে `AppointmentBookingFacade.book_appointment()` একটি সহজ এক-লাইনের ইন্টারফেস দেয়।
- **Rejected Alternative:** সব লজিক সরাসরি Flask-এর `appointment_routes.py` ফাইলে লিখে ফেলা (এতে কোড জটিল ও আন-টেস্টেবল হতো)।

---

## ৫. Double Booking ও Duplicate Booking কীভাবে আটকানো হয়?
দুই স্তরে সুরক্ষা (Two-Layer Protection) দেওয়া আছে:
1. **Application Layer (`app/patterns/facade.py` + `app/repositories/appointment_repo.py`):**
   - `slot["is_booked"]` চেক করে।
   - `has_doctor_conflict(...)`: ওই ডাক্তারের ওই তারিখ ও সময়ে কোনো non-cancelled বুকিং আছে কিনা চেক করে।
   - `has_patient_conflict(...)`: একই রোগী একই তারিখ ও সময়ে আরেকটি বুকিং করছে কিনা চেক করে। ধরা পড়লে `409 Conflict` এরর দেয়।
   - SQLite `UPDATE doctor_schedules SET is_booked = 1 WHERE id = ? AND is_booked = 0` দিয়ে অ্যাটোমিক লক করে।
2. **Database Layer (`app/database.py`):**
   - `idx_unique_active_doctor_slot` ও `idx_unique_active_patient_slot` নামের দুটি Partial Unique Index আছে (`WHERE status != 'cancelled'`)।

---

## ৬. TDD, Mocking এবং Selenium কীভাবে কাজ করে?
- **TDD (Red-Green-Refactor):**
  - প্রথমে `tests/test_patterns_tdd.py` লিখে টেস্ট রান করলে `ModuleNotFoundError` (**Red**) আসে; কোড লেখার পর পাস (**Green**) হয়।
  - `tests/test_services_tdd.py`-তে `test_create_slot_rejects_invalid_time_range` প্রথমে ফেল (**Red**) করে, তারপর `clinic_service.py`-তে `end_time <= start_time` চেক যোগ করলে পাস (**Green**) হয়।
  - শেষে `singleton.py`-তে `conn.close()` যোগ করে `ResourceWarning` দূর করা হয় (**Refactor**)।
- **Mocking:** ইমেইল/SMS পাঠানোর বাইরের ডিপেন্ডেন্সি (`NotificationGateway`) এবং Repository-কে `unittest.mock.MagicMock` দিয়ে নকল করা হয়েছে, যেন টেস্টগুলো ইন্টারনেট বা বাইরের সার্ভার ছাড়াই চলে।
- **Selenium (`tests/test_selenium_e2e.py`):** আসল Headless Chrome ব্রাউজার চালু করে Patient লগইন -> ডাক্তার সার্চ -> স্লট বুক -> Doctor লগইন করে Confirm -> Admin ড্যাশবোর্ড এবং `/apidocs/` Swagger পেজ টেস্ট করে।

---

## ৭. Git Branch, PR Revision এবং Merge Conflict
- প্রতিটি কাজ আলাদা `feature/...` ব্রাঞ্চে করে `--no-ff` দিয়ে `main`-এ merge করা হয়েছে।
- **PR #3 (Revised):** `feature/repositories-and-services`-এ প্রথমে স্লট টাইম ভ্যালিডেশন মিস হয়েছিল; রিভিউয়ের পর `5aa0e62` কমিটে ভ্যালিডেশন ও টেস্ট যোগ করে merge করা হয়।
- **Merge Conflict (PR #6):** `feature/health-cors-headers` এবং `feature/swagger-openapi` উভয়ই `app/__init__.py`-এর `/api/health` অংশ পরিবর্তন করেছিল। `git merge`-এ `CONFLICT (content)` দেখালে আমরা দুটি অংশই (`database: "sqlite3"` এবং `swagger_docs: "/apidocs"`) রেখে কনফ্লিক্ট সমাধান করি।

---

## ৮. ৫ মিনিটের লাইভ ডেমো স্ক্রিপ্ট (Viva Presentation Plan)
1. **মিনিট ০:০০ – ০:৪৫ (পরিচিতি ও রান):** টার্মিনালে `python run.py` দেখিয়ে `http://127.0.0.1:5000` ওপেন করো।
2. **মিনিট ০:৪৫ – ২:১৫ (Patient -> Doctor -> Admin ডেমো):**
   - Quick Demo button দিয়ে **Patient (Ayesha)** লগইন করো -> *Find Doctors* -> *View Slots & Book* -> একটি স্লট বুক করো।
   - আবার একই স্লট বুক করার চেষ্টা করে বা লজিক ব্যাখ্যা করে বলো কীভাবে Double Booking ব্লক হয়।
   - Logout করে **Doctor (Dr. Tariq)** লগইন করো -> নতুন স্লট যোগ করো বা পেন্ডিং অ্যাপয়েন্টমেন্ট `Confirm`/`Complete` করো।
   - Logout করে **Admin** লগইন করো -> Overview KPI এবং Department/Doctor ম্যানেজমেন্ট দেখাও।
3. **মিনিট ২:১৫ – ৩:১৫ (Swagger / OpenAPI 3.0):** `/apidocs/` খুলে দেখাও কীভাবে JWT Bearer Authorize করে লাইভ API টেস্ট করা যায়।
4. **মিনিট ৩:১৫ – ৪:১৫ (টেস্ট ও Git প্রমাণ):** টার্মিনালে `pytest --cov=app` (১১টি টেস্ট পাস, ৯২% কভারেজ) এবং `git log --graph --oneline --all` দেখাও।
5. **মিনিট ৪:১৫ – ৫:০০ (উপসংহার):** ৪টি ডিজাইন প্যাটার্ন ও শেখার অভিজ্ঞতা সংক্ষেপে বলো।

---

## ৯. ভাইভার সম্ভাব্য প্রশ্ন ও সহজ বাংলা উত্তর
1. **প্রশ্ন:** কেন Waterfall বা Spiral না নিয়ে Agile Scrum নিয়েছ?
   **উত্তর:** আমাদের সিস্টেমে ৩টি রোল ও ১২টি মডিউল আছে এবং Lab 2 থেকে Lab 6 পর্যন্ত ধাপে ধাপে ফিচার বেড়েছে। Agile Scrum-এ প্রতি স্প্রিন্টে ওয়ার্কিং সফটওয়্যার ডেলিভারি ও TDD টেস্টিং করা সহজ।
2. **প্রশ্ন:** তোমার Self-Directed Tool কী এবং কেন Postman বা Markdown নিলে না?
   **উত্তর:** Swagger/OpenAPI 3.0 (`docs/openapi.yaml` + `/apidocs/`)। এটি ইন্ডাস্ট্রি-স্ট্যান্ডার্ড, সরাসরি ব্রাউজার থেকে Try-it-out করা যায় এবং CI পাইপলাইনে অটোমেটিক ভ্যালিডেট করা যায়।
3. **প্রশ্ন:** Mocking কোথায় ব্যবহার করেছ?
   **উত্তর:** `AppointmentBookingFacade` ইউনিট টেস্টে Repository মক করতে এবং `NotificationService`-এ বাইরের `NotificationGateway` (ইমেইল/SMS ডিসপ্যাচ) মক করতে `MagicMock` ব্যবহার করেছি।
4. **প্রশ্ন:** দুইজন রোগী একসাথে একই স্লটে ক্লিক করলে কী হবে?
   **উত্তর:** অ্যাপ্লিকেশন লেয়ারে `is_booked = 0` চেকসহ atomic `UPDATE`, আর ডেটাবেস লেয়ারে SQLite-এর partial unique index (`idx_unique_active_doctor_slot`) থাকায় দ্বিতীয় রিকোয়েস্টটি `409 Conflict` পাবে—কখনোই double booking হবে না।
