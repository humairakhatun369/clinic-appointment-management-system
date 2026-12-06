const API = {
  tokenKey: "cams_jwt_token",
  userKey: "cams_user",

  getToken() {
    return localStorage.getItem(this.tokenKey) || "";
  },

  setSession(token, user) {
    localStorage.setItem(this.tokenKey, token);
    localStorage.setItem(this.userKey, JSON.stringify(user));
  },

  clearSession() {
    localStorage.removeItem(this.tokenKey);
    localStorage.removeItem(this.userKey);
  },

  getSavedUser() {
    try {
      return JSON.parse(localStorage.getItem(this.userKey) || "null");
    } catch {
      return null;
    }
  },

  escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  },

  toast(message, type = "info") {
    const container = document.getElementById("toast-container");
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = message;
    container.appendChild(el);
    setTimeout(() => el.remove(), 4000);
  },

  setLoading(isLoading) {
    const bar = document.getElementById("loading-bar");
    if (bar) bar.classList.toggle("hidden", !isLoading);
  },

  async request(path, options = {}) {
    this.setLoading(true);
    try {
      const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
      const token = this.getToken();
      if (token) headers.Authorization = `Bearer ${token}`;

      const res = await fetch(path, { ...options, headers });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(data.error || `Request failed (${res.status})`);
      }
      return data;
    } finally {
      this.setLoading(false);
    }
  },
};
