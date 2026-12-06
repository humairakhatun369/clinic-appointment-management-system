const AdminPortal = {
  getTabs(unreadCount) {
    return [
      { id: "dashboard", label: "Overview" },
      { id: "departments", label: "Departments" },
      { id: "doctors", label: "Doctors" },
      { id: "patients", label: "Patients" },
      { id: "appointments", label: "All Appointments" },
      { id: "notifications", label: `Alerts (${unreadCount})` },
    ];
  },

  async renderTab(tab, container) {
    if (tab === "dashboard") return this.renderDashboard(container);
    if (tab === "departments") return this.renderDepartments(container);
    if (tab === "doctors") return this.renderDoctors(container);
    if (tab === "patients") return this.renderPatients(container);
    if (tab === "appointments") return this.renderAppointments(container);
    if (tab === "notifications") return App.renderNotifications(container);
  },

  async renderDashboard(container) {
    const { stats } = await API.request("/api/admin/dashboard");
    const sb = stats.status_breakdown;
    container.innerHTML = `
      <div class="section-header">
        <div>
          <h2>Admin Overview Dashboard</h2>
          <p class="muted">Real-time clinic operational metrics across departments, doctors, and bookings.</p>
        </div>
      </div>
      <div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-label">Patients</div><div class="kpi-value">${stats.total_patients}</div></div>
        <div class="kpi-card"><div class="kpi-label">Doctors</div><div class="kpi-value">${stats.total_doctors}</div></div>
        <div class="kpi-card"><div class="kpi-label">Departments</div><div class="kpi-value">${stats.total_departments}</div></div>
        <div class="kpi-card"><div class="kpi-label">Total Appointments</div><div class="kpi-value">${stats.total_appointments}</div></div>
        <div class="kpi-card"><div class="kpi-label">Open Slots</div><div class="kpi-value">${stats.open_slots}</div></div>
      </div>
      <div class="card">
        <h3>Appointment Status Breakdown</h3>
        <div class="kpi-grid" style="margin-top:14px; margin-bottom:0">
          <div class="kpi-card"><div class="kpi-label">Pending</div><div class="kpi-value" style="color:var(--warning)">${sb.pending}</div></div>
          <div class="kpi-card"><div class="kpi-label">Confirmed</div><div class="kpi-value" style="color:var(--info)">${sb.confirmed}</div></div>
          <div class="kpi-card"><div class="kpi-label">Completed</div><div class="kpi-value" style="color:var(--success)">${sb.completed}</div></div>
          <div class="kpi-card"><div class="kpi-label">Cancelled</div><div class="kpi-value" style="color:var(--danger)">${sb.cancelled}</div></div>
        </div>
      </div>
    `;
  },

  async renderDepartments(container) {
    const { departments } = await API.request("/api/departments");
    container.innerHTML = `
      <div class="section-header">
        <div><h2>Department Management</h2><p class="muted">Create and manage clinic medical departments.</p></div>
      </div>
      <div class="grid-2">
        <div class="card">
          <h3>Add Department</h3>
          <form id="add-dept-form" class="form-stack">
            <div class="form-group"><label for="dept-name">Department Name *</label><input type="text" id="dept-name" required placeholder="e.g. Orthopedics" /></div>
            <div class="form-group"><label for="dept-desc">Description</label><textarea id="dept-desc" rows="3" placeholder="Department scope..."></textarea></div>
            <button type="submit" class="btn btn-primary" id="create-dept-btn">Create Department</button>
          </form>
        </div>
        <div class="card">
          <h3>Existing Departments (${departments.length})</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Name</th><th>Doctors</th><th>Action</th></tr></thead>
              <tbody>
                ${departments.map((d) => `
                  <tr>
                    <td><strong>${API.escapeHtml(d.name)}</strong><br><span class="muted">${API.escapeHtml(d.description)}</span></td>
                    <td>${d.doctor_count}</td>
                    <td><button type="button" class="btn btn-danger btn-sm del-dept-btn" data-id="${d.id}">Delete</button></td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;

    document.getElementById("add-dept-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await API.request("/api/admin/departments", {
          method: "POST",
          body: JSON.stringify({
            name: document.getElementById("dept-name").value,
            description: document.getElementById("dept-desc").value,
          }),
        });
        API.toast("Department created.", "success");
        await this.renderDepartments(container);
      } catch (err) {
        API.toast(err.message, "error");
      }
    });

    container.querySelectorAll(".del-dept-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await API.request(`/api/admin/departments/${btn.dataset.id}`, { method: "DELETE" });
          API.toast("Department deleted.", "success");
          await this.renderDepartments(container);
        } catch (err) {
          API.toast(err.message, "error");
        }
      });
    });
  },

  async renderDoctors(container) {
    const [{ departments }, { doctors }] = await Promise.all([
      API.request("/api/departments"),
      API.request("/api/doctors"),
    ]);

    container.innerHTML = `
      <div class="section-header">
        <div><h2>Doctor Management</h2><p class="muted">Onboard doctors and control availability status.</p></div>
      </div>
      <div class="grid-2">
        <div class="card">
          <h3>Onboard New Doctor</h3>
          <form id="add-doctor-form" class="form-stack">
            <div class="form-row">
              <div class="form-group"><label>Full Name *</label><input type="text" id="new-doc-name" required placeholder="Dr. Imran Ali" /></div>
              <div class="form-group"><label>Email *</label><input type="email" id="new-doc-email" required placeholder="imran@clinic.com" /></div>
            </div>
            <div class="form-row">
              <div class="form-group"><label>Department *</label>
                <select id="new-doc-dept" required>
                  ${departments.map((d) => `<option value="${d.id}">${API.escapeHtml(d.name)}</option>`).join("")}
                </select>
              </div>
              <div class="form-group"><label>Specialization *</label><input type="text" id="new-doc-spec" required placeholder="Orthopedic Surgeon" /></div>
            </div>
            <div class="form-row">
              <div class="form-group"><label>Consultation Fee (BDT)</label><input type="number" id="new-doc-fee" value="700" min="100" /></div>
              <div class="form-group"><label>Password</label><input type="password" id="new-doc-pass" value="Doctor@123" /></div>
            </div>
            <button type="submit" class="btn btn-primary" id="create-doctor-btn">Add Doctor Account</button>
          </form>
        </div>

        <div class="card">
          <h3>Clinic Doctors (${doctors.length})</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Doctor</th><th>Department</th><th>Fee</th><th>Availability</th></tr></thead>
              <tbody>
                ${doctors.map((d) => `
                  <tr>
                    <td><strong>${API.escapeHtml(d.full_name)}</strong><br><span class="muted">${API.escapeHtml(d.specialization)}</span></td>
                    <td>${API.escapeHtml(d.department_name)}</td>
                    <td>BDT ${d.consultation_fee}</td>
                    <td>
                      <button type="button" class="btn btn-sm ${d.is_available ? "btn-success" : "btn-danger"} toggle-doc-btn"
                        data-id="${d.id}" data-avail="${d.is_available ? 0 : 1}">
                        ${d.is_available ? "Available" : "Unavailable"}
                      </button>
                    </td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;

    document.getElementById("add-doctor-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await API.request("/api/admin/doctors", {
          method: "POST",
          body: JSON.stringify({
            full_name: document.getElementById("new-doc-name").value,
            email: document.getElementById("new-doc-email").value,
            department_id: Number(document.getElementById("new-doc-dept").value),
            specialization: document.getElementById("new-doc-spec").value,
            consultation_fee: Number(document.getElementById("new-doc-fee").value),
            password: document.getElementById("new-doc-pass").value,
          }),
        });
        API.toast("Doctor account created.", "success");
        await this.renderDoctors(container);
      } catch (err) {
        API.toast(err.message, "error");
      }
    });

    container.querySelectorAll(".toggle-doc-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await API.request(`/api/admin/doctors/${btn.dataset.id}`, {
            method: "PUT",
            body: JSON.stringify({ is_available: Number(btn.dataset.avail) }),
          });
          API.toast("Doctor availability updated.", "success");
          await this.renderDoctors(container);
        } catch (err) {
          API.toast(err.message, "error");
        }
      });
    });
  },

  async renderPatients(container) {
    const { patients } = await API.request("/api/admin/patients");
    container.innerHTML = `
      <div class="section-header"><div><h2>Registered Patients (${patients.length})</h2></div></div>
      <div class="card">
        <div class="table-wrap">
          <table>
            <thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Phone</th><th>Blood Group</th><th>Address</th></tr></thead>
            <tbody>
              ${patients.map((p) => `
                <tr>
                  <td>#${p.id}</td>
                  <td><strong>${API.escapeHtml(p.full_name)}</strong></td>
                  <td>${API.escapeHtml(p.email)}</td>
                  <td>${API.escapeHtml(p.phone || "—")}</td>
                  <td>${API.escapeHtml(p.blood_group || "—")}</td>
                  <td>${API.escapeHtml(p.address || "—")}</td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  async renderAppointments(container) {
    const { appointments } = await API.request("/api/appointments");
    container.innerHTML = `
      <div class="section-header"><div><h2>All Clinic Appointments (${appointments.length})</h2></div></div>
      <div class="card">
        <div class="table-wrap">
          <table>
            <thead><tr><th>ID</th><th>Patient</th><th>Doctor</th><th>Date &amp; Time</th><th>Status</th><th>Action</th></tr></thead>
            <tbody>
              ${appointments.map((a) => `
                <tr>
                  <td>#${a.id}</td>
                  <td>${API.escapeHtml(a.patient_name)}</td>
                  <td>${API.escapeHtml(a.doctor_name)}<br><span class="muted">${API.escapeHtml(a.department_name)}</span></td>
                  <td>${API.escapeHtml(a.appointment_date)} ${API.escapeHtml(a.start_time)}</td>
                  <td><span class="badge badge-${API.escapeHtml(a.status)}">${API.escapeHtml(a.status)}</span></td>
                  <td>
                    ${["pending", "confirmed"].includes(a.status)
                      ? `<button type="button" class="btn btn-danger btn-sm admin-cancel-btn" data-id="${a.id}">Cancel</button>`
                      : '<span class="muted">&mdash;</span>'}
                  </td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;

    container.querySelectorAll(".admin-cancel-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await API.request(`/api/appointments/${btn.dataset.id}/cancel`, { method: "PATCH" });
          API.toast("Appointment cancelled.", "success");
          await this.renderAppointments(container);
        } catch (err) {
          API.toast(err.message, "error");
        }
      });
    });
  },
};
