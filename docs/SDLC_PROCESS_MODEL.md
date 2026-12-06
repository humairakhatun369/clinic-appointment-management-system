# SDLC Process Model Selection & Justification

## 1. Chosen Process Model: Agile Scrum (Iterative & Incremental)

Consistent with the CSE 3206 Lab 2 project matrix (where *Clinic Management System* aligns with **Agile Scrum**), we adopted an **Agile Scrum** workflow organized into short, time-boxed sprints with incremental working deliverables at the end of each sprint.

### Sprint Breakdown in This Project
| Sprint | Deliverable Increment | Key Artifacts |
|---|---|---|
| **Sprint 1** | Requirements, Architecture, DB Schema, UI Prototype | SRS, UML diagrams, SQLite schema, UI wireframes |
| **Sprint 2** | Authentication, RBAC, User/Department/Doctor Modules | JWT auth, password hashing, Department & Doctor CRUD |
| **Sprint 3** | Schedules, Booking Engine, Design Patterns, Swagger | Singleton, Factory, Strategy, Facade, Conflict Guard, OpenAPI |
| **Sprint 4** | Frontend Portals (Patient, Doctor, Admin) & Notifications | Responsive SPA UI, real-time slot picker, Notification center |
| **Sprint 5** | TDD Unit Tests, Mocking, Selenium E2E, CI/CD | Pytest + coverage, Mock gateways, Selenium suite, GitHub Actions |

---

## 2. Justification for Agile Scrum
1. **Modular Multi-Role Complexity:** The Clinic Appointment Management System serves three distinct user roles (Patient, Doctor, Admin) across 12 interconnected features. Delivering role-by-role increments reduces integration risk.
2. **Evolving Requirements & Feedback:** UI ergonomics (e.g., interactive slot pickers, doctor filters, notification badges) benefit directly from reviewing working prototypes after each sprint rather than locking all UI details upfront.
3. **Continuous Testing & CI Integration:** Agile Scrum naturally pairs with Test-Driven Development (TDD), feature branches, Pull Request reviews, and automated GitHub Actions verification on every increment.
4. **Course Alignment:** Each lab milestone in CSE 3206 (Lab 2 MVP -> Lab 3 Design Patterns -> Lab 5 Testing -> Lab 6 Capstone & Self-Directed Tool) maps directly to iterative sprints building on a clean, working baseline.

---

## 3. Comparison with Rejected Alternative Models

| Criteria | **Agile Scrum (Selected)** | **Waterfall (Rejected)** | **Spiral Model (Rejected)** |
|---|---|---|---|
| **Adaptability to Changes** | High — backlog reprioritization between sprints | Low — requirements frozen after Phase 1; late UI/API changes are costly | High — supports iterative refinement |
| **Working Software Visibility** | Every sprint produces a runnable, testable increment | Only at the end of implementation phase | After each risk-driven cycle |
| **Overhead & Complexity** | Lightweight ceremonies suitable for a 1–3 person dev team | Rigid documentation gates slow down UI/UX iteration | Heavy formal risk-analysis overhead unnecessary for a standard clinic web app |
| **Fit for CAMS** | Ideal for modular web apps with API + UI + TDD | Poor fit because booking UX & API contracts evolve during implementation | Overkill because clinic scheduling carries low technical/R&D uncertainty |

### Why Waterfall Was Rejected
In Waterfall, testing and UI validation happen only after backend implementation finishes. If a flaw in the booking flow or slot-conflict UX were discovered late, backtracking through SRS, design, and code would cause severe rework.

### Why Spiral Was Rejected
The Spiral model is designed for high-risk, large-scale, or safety-critical R&D systems requiring extensive risk prototyping at every loop. A standard clinic appointment web system has well-understood domain rules, making heavy formal risk analysis unnecessary overhead compared to Agile Scrum.
