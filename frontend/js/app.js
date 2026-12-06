const App = {
  user: null,
  activeTab: "dashboard",
  unreadCount: 0,

  async init() {
    this.bindAuthEvents();
    this.bindModalEvents();

    const saved = API.getSavedUser();
    if (API.getToken() && saved) {
      try {
        const { user } = await API.request("/api/auth/me");
        this.user = user;
        await this.enterPortal();
        return;
      } catch {
        API.clearSession();
      }
    }
    this.showAuthView();
  },

  bindAuthEvents() {
    document.getElementById("tab-login-btn").addEventListener("click", () => {
      document.getElementById("tab-login-btn").classList.add("active");
      document.getElementById("tab-register-btn").classList.remove("active");
      document.getElementById("login-form").classList.remove("hidden");
      document.getElementById("register-form").classList.add("hidden");
    });

    document.getElementById("tab-register-btn").addEventListener("click", () => {
      document.getElementById("tab-register-btn").classList.add("active");
      document.getElementById("tab-login-btn").classList.remove("active");
      document.getElementById("register-form").classList.remove("hidden");
      document.getElementById("login-form").classList.add("hidden");
    });

    document.getElementById("demo-patient-btn").addEventListener("click", () => {
      document.getElementById("tab-login-btn").click();
      document.getElementById("login-email").value = "ayesha@clinic.com";
      document.getElementById("login-password").value = "Patient@123";
    });
    document.getElementById("demo-doctor-btn").addEventListener("click", () => {
      document.getElementById("tab-login-btn").click();
      document.getElementById("login-email").value = "tariq@clinic.com";
      document.getElementById("login-password").value = "Doctor@123";
    });
    document.getElementById("demo-admin-btn").addEventListener("click", () => {
      document.getElementById("tab-login-btn").click();
      document.getElementById("login-email").value = "admin@clinic.com";
      document.getElementById("login-password").value = "Admin@123";
    });

    document.getElementById("login-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const res = await API.request("/api/auth/login", {
          method: "POST",
          body: JSON.stringify({
            email: document.getElementById("login-email").value,
            password: document.getElementById("login-password").value,
          }),
        });
        API.setSession(res.token, res.user);
        this.user = res.user;
        API.toast(`Welcome back, ${res.user.full_name}!`, "success");
        await this.enterPortal();
      } catch (err) {
        API.toast(err.message, "error");
      }
    });

    document.getElementById("register-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const res = await API.request("/api/auth/register", {
          method: "POST",
          body: JSON.stringify({
            full_name: document.getElementById("reg-name").value,
            email: document.getElementById("reg-email").value,
            phone: document.getElementById("reg-phone").value,
            password: document.getElementById("reg-password").value,
            blood_group: document.getElementById("reg-blood").value,
            address: document.getElementById("reg-address").value,
          }),
        });
        API.setSession(res.token, res.user);
        this.user = res.user;
        API.toast("Patient account created successfully!", "success");
        await this.enterPortal();
      } catch (err) {
        API.toast(err.message, "error");
      }
    });

    document.getElementById("logout-btn").addEventListener("click", () => {
      API.clearSession();
      this.user = null;
      this.showAuthView();
      API.toast("Signed out safely.", "info");
    });
  },

  bindModalEvents() {
    const closeModal = () => document.getElementById("booking-modal").classList.add("hidden");
    document.getElementById("close-booking-modal").addEventListener("click", closeModal);
    document.getElementById("cancel-booking-modal").addEventListener("click", closeModal);
    document.getElementById("booking-type").addEventListener("change", () => PatientPortal.updateFeePreview());

    document.getElementById("booking-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const scheduleId = document.getElementById("booking-schedule-id").value;
      if (!scheduleId) {
        API.toast("Please select an available time slot first.", "error");
        return;
      }
      try {
        await API.request("/api/appointments", {
          method: "POST",
          body: JSON.stringify({
            doctor_id: Number(document.getElementById("booking-doctor-id").value),
            schedule_id: Number(scheduleId),
            appointment_type: document.getElementById("booking-type").value,
            reason: document.getElementById("booking-reason").value,
          }),
        });
        closeModal();
        API.toast("Appointment booked successfully!", "success");
        await this.refreshNavBadges();
        await this.switchTab("appointments");
      } catch (err) {
        API.toast(err.message, "error");
      }
    });
  },

  getPortalController() {
    if (this.user.role === "patient") return PatientPortal;
    if (this.user.role === "doctor") return DoctorPortal;
    return AdminPortal;
  },

  showAuthView() {
    document.getElementById("auth-section").classList.remove("hidden");
    document.getElementById("portal-section").classList.add("hidden");
    document.getElementById("main-nav").classList.add("hidden");
    document.getElementById("user-pill").classList.add("hidden");
    document.getElementById("logout-btn").classList.add("hidden");
  },

  async enterPortal() {
    document.getElementById("auth-section").classList.add("hidden");
    document.getElementById("portal-section").classList.remove("hidden");
    document.getElementById("main-nav").classList.remove("hidden");
    document.getElementById("user-pill").classList.remove("hidden");
    document.getElementById("logout-btn").classList.remove("hidden");
    document.getElementById("user-pill-name").textContent = this.user.full_name;
    document.getElementById("user-pill-role").textContent = this.user.role;

    this.activeTab = "dashboard";
    await this.refreshNavBadges();
    await this.switchTab("dashboard");
  },

  async refreshNavBadges() {
    try {
      const { unread_count } = await API.request("/api/notifications");
      this.unreadCount = unread_count;
    } catch {
      this.unreadCount = 0;
    }
    this.renderNav();
  },

  renderNav() {
    const portal = this.getPortalController();
    const tabs = portal.getTabs(this.unreadCount);
    const nav = document.getElementById("main-nav");
    nav.innerHTML = tabs
      .map(
        (t) => `<button type="button" class="nav-btn ${t.id === this.activeTab ? "active" : ""}" data-tab="${t.id}">${API.escapeHtml(t.label)}</button>`
      )
      .join("");
    nav.querySelectorAll(".nav-btn").forEach((btn) => {
      btn.addEventListener("click", () => this.switchTab(btn.dataset.tab));
    });
  },

  async switchTab(tab) {
    this.activeTab = tab;
    this.renderNav();
    const container = document.getElementById("portal-content");
    try {
      await this.getPortalController().renderTab(tab, container);
    } catch (err) {
      API.toast(err.message, "error");
    }
  },

  async renderNotifications(container) {
    const { notifications } = await API.request("/api/notifications");
    container.innerHTML = `
      <div class="section-header">
        <div><h2>Notifications</h2><p class="muted">Real-time booking, confirmation, and cancellation alerts.</p></div>
        <button type="button" class="btn btn-soft btn-sm" id="mark-all-read-btn">Mark All Read</button>
      </div>
      <div class="card">
        ${!notifications.length ? '<p class="muted">No notifications yet.</p>' : notifications.map((n) => `
          <div style="display:flex; justify-content:space-between; align-items:center; gap:12px; padding:12px 0; border-bottom:1px solid var(--slate-200)">
            <div>
              <strong>${API.escapeHtml(n.title)}</strong>
              ${n.is_read ? "" : '<span class="badge badge-unread">Unread</span>'}
              <div class="muted">${API.escapeHtml(n.message)}</div>
              <small class="muted">${API.escapeHtml(n.created_at)}</small>
            </div>
            ${n.is_read ? "" : `<button type="button" class="btn btn-outline btn-sm mark-read-btn" data-id="${n.id}">Mark Read</button>`}
          </div>
        `).join("")}
      </div>
    `;

    document.getElementById("mark-all-read-btn").addEventListener("click", async () => {
      await API.request("/api/notifications/read-all", { method: "PATCH" });
      await this.refreshNavBadges();
      await this.renderNotifications(container);
    });
    container.querySelectorAll(".mark-read-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        await API.request(`/api/notifications/${btn.dataset.id}/read`, { method: "PATCH" });
        await this.refreshNavBadges();
        await this.renderNotifications(container);
      });
    });
  },
};

document.addEventListener("DOMContentLoaded", () => App.init());
