const DoctorPortal = {
  getTabs(unreadCount) {
    return [
      { id: "dashboard", label: "Dashboard" },
      { id: "schedule", label: "My Schedule" },
      { id: "appointments", label: "Patient Queue" },
      { id: "notifications", label: `Notifications (${unreadCount})` },
    ];
  },

  async renderTab(tab, container) {
    if (tab === "dashboard") return this.renderDashboard(container);
    if (tab === "schedule") return this.renderSchedule(container);
    if (tab === "appointments") return this.renderAppointments(container);
    if (tab === "notifications") return App.renderNotifications(container);
  },

  async renderDashboard(container) {
    const [{ doctor, slots }, { appointments }, { unread_count }] = await Promise.all([
      API.request("/api/schedules/mine"),
      API.request("/api/appointments"),
      API.request("/api/notifications"),
    ]);

    const pending = appointments.filter((a) => a.status === "pending").length;
    const confirmed = appointments.filter((a) => a.status === "confirmed").length;
    const openSlots = slots.filter((s) => !s.is_booked).length;

    container.innerHTML = `
      <div class="section-header">
        <div>
          <h2>Doctor Dashboard &mdash; ${API.escapeHtml(doctor.full_name)}</h2>
          <p class="muted">${API.escapeHtml(doctor.department_name)} &bull; ${API.escapeHtml(doctor.specialization)} &bull; Fee: BDT ${doctor.consultation_fee}</p>
        </div>
        <button type="button" class="btn btn-primary" id="doc-manage-slots-btn">+ Manage Schedule Slots</button>
      </div>

      <div class="kpi-grid">
        <div class="kpi-card"><div class="kpi-label">Total Appointments</div><div class="kpi-value">${appointments.length}</div></div>
        <div class="kpi-card"><div class="kpi-label">Pending Approval</div><div class="kpi-value">${pending}</div></div>
        <div class="kpi-card"><div class="kpi-label">Confirmed Visits</div><div class="kpi-value">${confirmed}</div></div>
        <div class="kpi-card"><div class="kpi-label">Open Slots</div><div class="kpi-value">${openSlots}</div></div>
        <div class="kpi-card"><div class="kpi-label">Unread Alerts</div><div class="kpi-value">${unread_count}</div></div>
      </div>

      <div class="card">
        <h3>Active Patient Appointments</h3>
        ${this.buildQueueTable(appointments.filter((a) => ["pending", "confirmed"].includes(a.status)))}
      </div>
    `;

    document.getElementById("doc-manage-slots-btn")?.addEventListener("click", () => App.switchTab("schedule"));
    this.bindStatusActions(container, () => this.renderDashboard(container));
  },

  async renderSchedule(container) {
    const { slots } = await API.request("/api/schedules/mine");
    container.innerHTML = `
      <div class="section-header">
        <div>
          <h2>Manage Availability Slots</h2>
          <p class="muted">Add consultation time slots and remove unbooked slots.</p>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h3>Add New Time Slot</h3>
          <form id="create-slot-form" class="form-stack">
            <div class="form-group">
              <label for="slot-date">Date *</label>
              <input type="date" id="slot-date" required value="2026-12-15" />
            </div>
            <div class="form-row">
              <div class="form-group">
                <label for="slot-start">Start Time *</label>
                <input type="time" id="slot-start" required value="09:00" />
              </div>
              <div class="form-group">
                <label for="slot-end">End Time *</label>
                <input type="time" id="slot-end" required value="09:30" />
              </div>
            </div>
            <button type="submit" class="btn btn-primary" id="add-slot-btn">Add Time Slot</button>
          </form>
        </div>

        <div class="card">
          <h3>Configured Time Slots (${slots.length})</h3>
          ${!slots.length ? '<p class="muted">No slots created yet.</p>' : `
            <div class="table-wrap">
              <table>
                <thead><tr><th>Date</th><th>Time</th><th>Status</th><th>Action</th></tr></thead>
                <tbody>
                  ${slots.map((s) => `
                    <tr>
                      <td>${API.escapeHtml(s.slot_date)}</td>
                      <td>${API.escapeHtml(s.start_time)} - ${API.escapeHtml(s.end_time)}</td>
                      <td><span class="badge ${s.is_booked ? "badge-confirmed" : "badge-completed"}">${s.is_booked ? "Booked" : "Open"}</span></td>
                      <td>
                        ${s.is_booked ? '<span class="muted">Locked</span>' : `<button type="button" class="btn btn-danger btn-sm del-slot-btn" data-id="${s.id}">Delete</button>`}
                      </td>
                    </tr>
                  `).join("")}
                </tbody>
              </table>
            </div>
          `}
        </div>
      </div>
    `;

    document.getElementById("create-slot-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await API.request("/api/schedules", {
          method: "POST",
          body: JSON.stringify({
            slot_date: document.getElementById("slot-date").value,
            start_time: document.getElementById("slot-start").value,
            end_time: document.getElementById("slot-end").value,
          }),
        });
        API.toast("Time slot added.", "success");
        await this.renderSchedule(container);
      } catch (err) {
        API.toast(err.message, "error");
      }
    });

    container.querySelectorAll(".del-slot-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await API.request(`/api/schedules/${btn.dataset.id}`, { method: "DELETE" });
          API.toast("Slot removed.", "success");
          await this.renderSchedule(container);
        } catch (err) {
          API.toast(err.message, "error");
        }
      });
    });
  },

  async renderAppointments(container) {
    const { appointments } = await API.request("/api/appointments");
    container.innerHTML = `
      <div class="section-header">
        <div>
          <h2>Appointments &amp; Consultation History</h2>
          <p class="muted">Confirm bookings, record consultation notes, and complete visits.</p>
        </div>
      </div>
      <div class="card">
        ${this.buildQueueTable(appointments)}
      </div>
    `;
    this.bindStatusActions(container, () => this.renderAppointments(container));
  },

  buildQueueTable(appointments) {
    if (!appointments.length) return `<p class="muted">No appointments in queue.</p>`;
    return `
      <div class="table-wrap">
        <table>
          <thead><tr><th>ID</th><th>Patient</th><th>Date &amp; Time</th><th>Type</th><th>Status</th><th>Clinical Notes</th><th>Actions</th></tr></thead>
          <tbody>
            ${appointments.map((a) => `
              <tr>
                <td>#${a.id}</td>
                <td><strong>${API.escapeHtml(a.patient_name)}</strong><br><span class="muted">${API.escapeHtml(a.patient_phone || a.patient_email)}</span></td>
                <td>${API.escapeHtml(a.appointment_date)}<br><span class="muted">${API.escapeHtml(a.start_time)} - ${API.escapeHtml(a.end_time)}</span></td>
                <td>${API.escapeHtml(a.appointment_type)}</td>
                <td><span class="badge badge-${API.escapeHtml(a.status)}">${API.escapeHtml(a.status)}</span></td>
                <td>
                  <input type="text" class="doc-notes-input" data-id="${a.id}" value="${API.escapeHtml(a.notes)}" placeholder="Add clinical notes..." style="padding:6px 8px; border:1px solid var(--slate-200); border-radius:6px; width:170px;" />
                </td>
                <td style="display:flex; gap:6px; flex-wrap:wrap">
                  ${a.status === "pending" ? `<button type="button" class="btn btn-soft btn-sm doc-status-btn" data-id="${a.id}" data-status="confirmed">Confirm</button>` : ""}
                  ${a.status === "confirmed" ? `<button type="button" class="btn btn-success btn-sm doc-status-btn" data-id="${a.id}" data-status="completed">Complete</button>` : ""}
                  ${["pending", "confirmed"].includes(a.status) ? `<button type="button" class="btn btn-danger btn-sm doc-status-btn" data-id="${a.id}" data-status="cancelled">Cancel</button>` : ""}
                </td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    `;
  },

  bindStatusActions(scopeEl, onDone) {
    scopeEl.querySelectorAll(".doc-status-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const apptId = btn.dataset.id;
        const status = btn.dataset.status;
        const noteInput = scopeEl.querySelector(`.doc-notes-input[data-id="${apptId}"]`);
        try {
          await API.request(`/api/appointments/${apptId}/status`, {
            method: "PATCH",
            body: JSON.stringify({ status, notes: noteInput ? noteInput.value : "" }),
          });
          API.toast(`Appointment #${apptId} marked ${status}.`, "success");
          await onDone();
        } catch (err) {
          API.toast(err.message, "error");
        }
      });
    });
  },
};
