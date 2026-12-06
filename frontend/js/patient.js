const PatientPortal = {
  currentDoctorFee: 0,

  getTabs(unreadCount) {
    return [
      { id: "dashboard", label: "Dashboard" },
      { id: "doctors", label: "Find Doctors" },
      { id: "appointments", label: "My Appointments" },
      { id: "profile", label: "My Profile" },
      { id: "notifications", label: `Notifications (${unreadCount})` },
    ];
  },

  async renderTab(tab, container) {
    if (tab === "dashboard") return this.renderDashboard(container);
    if (tab === "doctors") return this.renderDoctors(container);
    if (tab === "appointments") return this.renderAppointments(container);
    if (tab === "profile") return this.renderProfile(container);
    if (tab === "notifications") return App.renderNotifications(container);
  },

  async renderDashboard(container) {
    const [{ appointments }, { notifications, unread_count }, { doctors }] = await Promise.all([
      API.request("/api/appointments"),
      API.request("/api/notifications"),
      API.request("/api/doctors?available_only=true"),
    ]);

    const upcoming = appointments.filter((a) => ["pending", "confirmed"].includes(a.status));
    const completed = appointments.filter((a) => a.status === "completed");

    container.innerHTML = `
      <div class="section-header">
        <div>
          <h2>Patient Dashboard</h2>
          <p class="muted">Overview of your clinic visits, open specialists, and recent alerts.</p>
        </div>
        <button class="btn btn-primary" id="quick-find-doctors-btn" type="button">+ Book New Appointment</button>
      </div>

      <div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-label">Total Bookings</div><div class="kpi-value">${appointments.length}</div></div>
        <div class="kpi-card"><div class="kpi-label">Upcoming Visits</div><div class="kpi-value">${upcoming.length}</div></div>
        <div class="kpi-card"><div class="kpi-label">Completed Visits</div><div class="kpi-value">${completed.length}</div></div>
        <div class="kpi-card"><div class="kpi-label">Unread Alerts</div><div class="kpi-value">${unread_count}</div></div>
        <div class="kpi-card"><div class="kpi-label">Active Doctors</div><div class="kpi-value">${doctors.length}</div></div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h3>Upcoming Appointments</h3>
          ${this.buildAppointmentsTable(upcoming, true)}
        </div>
        <div class="card">
          <h3>Recent Notifications</h3>
          ${notifications.length === 0 ? '<p class="muted">No notifications yet.</p>' : notifications.slice(0, 5).map((n) => `
            <div style="padding:10px 0; border-bottom:1px solid var(--slate-200)">
              <strong>${API.escapeHtml(n.title)}</strong>
              ${n.is_read ? "" : '<span class="badge badge-unread">New</span>'}
              <div class="muted">${API.escapeHtml(n.message)}</div>
            </div>
          `).join("")}
        </div>
      </div>
    `;

    document.getElementById("quick-find-doctors-btn")?.addEventListener("click", () => App.switchTab("doctors"));
    this.bindCancelButtons(container, () => this.renderDashboard(container));
  },

  async renderDoctors(container) {
    const { departments } = await API.request("/api/departments");
    container.innerHTML = `
      <div class="section-header">
        <div>
          <h2>Find Doctors &amp; Book Slots</h2>
          <p class="muted">Filter by specialist name, specialization, or clinic department.</p>
        </div>
      </div>
      <div class="filter-bar">
        <input type="text" id="doc-search-input" placeholder="Search doctor or specialty..." />
        <select id="doc-dept-filter">
          <option value="">All Departments</option>
          ${departments.map((d) => `<option value="${d.id}">${API.escapeHtml(d.name)}</option>`).join("")}
        </select>
        <button type="button" class="btn btn-primary" id="doc-filter-btn">Search</button>
      </div>
      <div id="doctors-grid" class="cards-grid"></div>
    `;

    const loadList = async () => {
      const search = encodeURIComponent(document.getElementById("doc-search-input").value.trim());
      const dept = document.getElementById("doc-dept-filter").value;
      const qs = `?available_only=true&search=${search}${dept ? `&department_id=${dept}` : ""}`;
      const { doctors } = await API.request(`/api/doctors${qs}`);
      const grid = document.getElementById("doctors-grid");
      if (!doctors.length) {
        grid.innerHTML = `<div class="card"><p class="muted">No matching doctors found.</p></div>`;
        return;
      }
      grid.innerHTML = doctors.map((doc) => `
        <div class="card">
          <div class="section-header" style="margin-bottom:8px">
            <h3 style="margin:0">${API.escapeHtml(doc.full_name)}</h3>
            <span class="badge badge-confirmed">${API.escapeHtml(doc.department_name)}</span>
          </div>
          <p style="margin:0 0 6px; font-weight:600; color:var(--primary)">${API.escapeHtml(doc.specialization)}</p>
          <p class="muted" style="margin:0 0 10px">${API.escapeHtml(doc.qualification)} &bull; ${doc.experience_years} yrs exp</p>
          <p class="muted" style="margin:0 0 12px">${API.escapeHtml(doc.bio || "Experienced specialist available for clinic visits.")}</p>
          <div style="display:flex; justify-content:space-between; align-items:center">
            <strong>Fee: BDT ${doc.consultation_fee}</strong>
            <button type="button" class="btn btn-primary btn-sm open-book-btn" data-doctor-id="${doc.id}">
              View Slots &amp; Book
            </button>
          </div>
        </div>
      `).join("");

      grid.querySelectorAll(".open-book-btn").forEach((btn) => {
        btn.addEventListener("click", () => this.openBookingModal(Number(btn.dataset.doctorId)));
      });
    };

    document.getElementById("doc-filter-btn").addEventListener("click", loadList);
    document.getElementById("doc-dept-filter").addEventListener("change", loadList);
    await loadList();
  },

  async openBookingModal(doctorId) {
    const [{ doctor }, { slots }] = await Promise.all([
      API.request(`/api/doctors/${doctorId}`),
      API.request(`/api/doctors/${doctorId}/slots`),
    ]);

    this.currentDoctorFee = Number(doctor.consultation_fee);
    document.getElementById("booking-doctor-id").value = doctor.id;
    document.getElementById("booking-schedule-id").value = "";
    document.getElementById("booking-reason").value = "";
    document.getElementById("booking-type").value = "standard";
    document.getElementById("modal-doctor-title").textContent = `Book with ${doctor.full_name}`;
    document.getElementById("modal-doctor-meta").textContent = `${doctor.department_name} • ${doctor.specialization} • Base Fee: BDT ${doctor.consultation_fee}`;
    this.updateFeePreview();

    const grid = document.getElementById("modal-slots-grid");
    if (!slots.length) {
      grid.innerHTML = `<p class="muted">No schedule slots available yet for this doctor.</p>`;
    } else {
      grid.innerHTML = slots.map((s) => `
        <button type="button" class="slot-chip ${s.is_booked ? "booked" : ""}"
          data-slot-id="${s.id}" ${s.is_booked ? "disabled" : ""}>
          <div><strong>${API.escapeHtml(s.slot_date)}</strong></div>
          <div>${API.escapeHtml(s.start_time)} - ${API.escapeHtml(s.end_time)}</div>
          <div>${s.is_booked ? "Booked" : "Available"}</div>
        </button>
      `).join("");

      grid.querySelectorAll(".slot-chip:not(.booked)").forEach((chip) => {
        chip.addEventListener("click", () => {
          grid.querySelectorAll(".slot-chip").forEach((c) => c.classList.remove("selected"));
          chip.classList.add("selected");
          document.getElementById("booking-schedule-id").value = chip.dataset.slotId;
        });
      });
    }

    document.getElementById("booking-modal").classList.remove("hidden");
  },

  updateFeePreview() {
    const type = document.getElementById("booking-type").value;
    const fee = type === "urgent" ? this.currentDoctorFee * 1.5 : this.currentDoctorFee;
    document.getElementById("booking-fee-preview").textContent = `BDT ${fee.toFixed(0)}`;
  },

  async renderAppointments(container) {
    const { appointments } = await API.request("/api/appointments");
    container.innerHTML = `
      <div class="section-header">
        <div>
          <h2>My Appointments &amp; History</h2>
          <p class="muted">Track upcoming visits, cancel bookings, and inspect clinical notes.</p>
        </div>
        <select id="patient-status-filter" style="padding:8px 12px; border-radius:8px; border:1px solid var(--slate-200)">
          <option value="">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="confirmed">Confirmed</option>
          <option value="completed">Completed</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>
      <div class="card" id="patient-appts-table-wrap">
        ${this.buildAppointmentsTable(appointments, true)}
      </div>
    `;

    const refresh = async (statusFilter = "") => {
      const qs = statusFilter ? `?status=${encodeURIComponent(statusFilter)}` : "";
      const data = await API.request(`/api/appointments${qs}`);
      const wrap = document.getElementById("patient-appts-table-wrap");
      wrap.innerHTML = this.buildAppointmentsTable(data.appointments, true);
      this.bindCancelButtons(wrap, () => refresh(statusFilter));
    };

    document.getElementById("patient-status-filter").addEventListener("change", (e) => refresh(e.target.value));
    this.bindCancelButtons(container, () => refresh(document.getElementById("patient-status-filter").value));
  },

  buildAppointmentsTable(appointments, allowCancel) {
    if (!appointments.length) return `<p class="muted">No appointments found.</p>`;
    return `
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th><th>Doctor</th><th>Date &amp; Time</th><th>Type</th><th>Fee</th><th>Status</th><th>Reason / Notes</th><th>Action</th>
            </tr>
          </thead>
          <tbody>
            ${appointments.map((a) => `
              <tr>
                <td>#${a.id}</td>
                <td><strong>${API.escapeHtml(a.doctor_name)}</strong><br><span class="muted">${API.escapeHtml(a.department_name)}</span></td>
                <td>${API.escapeHtml(a.appointment_date)}<br><span class="muted">${API.escapeHtml(a.start_time)} - ${API.escapeHtml(a.end_time)}</span></td>
                <td>${API.escapeHtml(a.appointment_type)}</td>
                <td>BDT ${a.fee_amount}</td>
                <td><span class="badge badge-${API.escapeHtml(a.status)}">${API.escapeHtml(a.status)}</span></td>
                <td>${API.escapeHtml(a.reason)}${a.notes ? `<br><small class="muted">Note: ${API.escapeHtml(a.notes)}</small>` : ""}</td>
                <td>
                  ${allowCancel && ["pending", "confirmed"].includes(a.status)
                    ? `<button type="button" class="btn btn-danger btn-sm cancel-appt-btn" data-id="${a.id}">Cancel</button>`
                    : `<span class="muted">&mdash;</span>`}
                </td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    `;
  },

  bindCancelButtons(scopeEl, onDone) {
    scopeEl.querySelectorAll(".cancel-appt-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await API.request(`/api/appointments/${btn.dataset.id}/cancel`, { method: "PATCH" });
          API.toast("Appointment cancelled and slot released.", "success");
          await onDone();
          await App.refreshNavBadges();
        } catch (err) {
          API.toast(err.message, "error");
        }
      });
    });
  },

  async renderProfile(container) {
    const { profile } = await API.request("/api/patients/profile");
    container.innerHTML = `
      <div class="section-header">
        <div>
          <h2>My Patient Profile</h2>
          <p class="muted">Keep your contact and medical profile up to date.</p>
        </div>
      </div>
      <div class="card" style="max-width:680px">
        <form id="patient-profile-form" class="form-stack">
          <div class="form-row">
            <div class="form-group"><label>Full Name</label><input type="text" id="prof-name" value="${API.escapeHtml(profile.full_name)}" required /></div>
            <div class="form-group"><label>Phone</label><input type="text" id="prof-phone" value="${API.escapeHtml(profile.phone)}" /></div>
          </div>
          <div class="form-row">
            <div class="form-group"><label>Date of Birth</label><input type="date" id="prof-dob" value="${API.escapeHtml(profile.date_of_birth)}" /></div>
            <div class="form-group"><label>Blood Group</label><input type="text" id="prof-blood" value="${API.escapeHtml(profile.blood_group)}" placeholder="e.g. O+" /></div>
          </div>
          <div class="form-row">
            <div class="form-group"><label>Gender</label><input type="text" id="prof-gender" value="${API.escapeHtml(profile.gender)}" /></div>
            <div class="form-group"><label>Emergency Contact</label><input type="text" id="prof-emergency" value="${API.escapeHtml(profile.emergency_contact)}" /></div>
          </div>
          <div class="form-group"><label>Address</label><input type="text" id="prof-address" value="${API.escapeHtml(profile.address)}" /></div>
          <button type="submit" class="btn btn-primary" id="save-profile-btn">Save Profile</button>
        </form>
      </div>
    `;

    document.getElementById("patient-profile-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const res = await API.request("/api/patients/profile", {
          method: "PUT",
          body: JSON.stringify({
            full_name: document.getElementById("prof-name").value,
            phone: document.getElementById("prof-phone").value,
            date_of_birth: document.getElementById("prof-dob").value,
            blood_group: document.getElementById("prof-blood").value,
            gender: document.getElementById("prof-gender").value,
            emergency_contact: document.getElementById("prof-emergency").value,
            address: document.getElementById("prof-address").value,
          }),
        });
        document.getElementById("user-pill-name").textContent = res.profile.full_name;
        API.toast("Profile updated successfully.", "success");
      } catch (err) {
        API.toast(err.message, "error");
      }
    });
  },
};
