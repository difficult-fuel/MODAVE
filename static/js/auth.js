import { apiFetch } from "./api.js";
import { closeModal, escapeHtml, openModal, showToast, state, updateHeaderBadges } from "./state.js";

let afterAuthCallback = null;

export async function refreshAuth() {
  const data = await apiFetch("/api/auth/me");
  state.user = data.user || null;
  updateHeaderBadges();
}

export function openAuthModal(initialTab = "login", { notice = "", onSuccess = null } = {}) {
  afterAuthCallback = onSuccess;
  renderAuthTabs(initialTab, notice);
}

function renderAuthTabs(activeTab, notice = "", errorMsg = "") {
  const noticeHtml = notice ? `<div class="form-success">${escapeHtml(notice)}</div>` : "";
  const errorHtml = errorMsg ? `<div class="form-error">${escapeHtml(errorMsg)}</div>` : "";

  const formHtml =
    activeTab === "login"
      ? `
        <form id="loginForm" class="form-grid" novalidate>
          <div class="field">
            <label for="loginEmail">Email Address</label>
            <input id="loginEmail" name="email" type="email" required placeholder="you@example.com">
          </div>
          <div class="field">
            <label for="loginPassword">Password</label>
            <input id="loginPassword" name="password" type="password" required placeholder="Enter your password">
          </div>
          <button type="submit" class="primary-btn" id="loginSubmitBtn">Sign In</button>
          <button type="button" class="secondary-btn" id="fillDemoBtn">Use Demo Account (demo@modave.in)</button>
        </form>
      `
      : `
        <form id="registerForm" class="form-grid" novalidate>
          <div class="field">
            <label for="regName">Full Name</label>
            <input id="regName" name="full_name" type="text" required minlength="2" placeholder="Aarav Mehta">
          </div>
          <div class="form-two-col">
            <div class="field">
              <label for="regEmail">Email Address</label>
              <input id="regEmail" name="email" type="email" required placeholder="you@example.com">
            </div>
            <div class="field">
              <label for="regPhone">Mobile Number (Optional)</label>
              <input id="regPhone" name="phone" type="tel" placeholder="10-digit Indian mobile">
            </div>
          </div>
          <div class="field">
            <label for="regPassword">Password (min 8 chars, include letter &amp; number)</label>
            <input id="regPassword" name="password" type="password" required minlength="8" placeholder="Create a strong password">
          </div>
          <button type="submit" class="primary-btn" id="regSubmitBtn">Create Account</button>
        </form>
      `;

  const body = openModal(
    "MODAVÉ ACCOUNT",
    `
      <div class="tabs">
        <button type="button" class="tab-btn ${activeTab === "login" ? "active" : ""}" data-auth-tab="login">Sign In</button>
        <button type="button" class="tab-btn ${activeTab === "register" ? "active" : ""}" data-auth-tab="register">Create Account</button>
      </div>
      ${noticeHtml}
      ${errorHtml}
      ${formHtml}
    `
  );

  body.querySelectorAll("[data-auth-tab]").forEach((btn) => {
    btn.addEventListener("click", () => renderAuthTabs(btn.dataset.authTab, notice));
  });

  if (activeTab === "login") {
    body.querySelector("#fillDemoBtn").addEventListener("click", () => {
      body.querySelector("#loginEmail").value = "demo@modave.in";
      body.querySelector("#loginPassword").value = "Modave@2026";
    });

    body.querySelector("#loginForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const btn = body.querySelector("#loginSubmitBtn");
      btn.disabled = true;
      try {
        const res = await apiFetch("/api/auth/login", {
          method: "POST",
          body: {
            email: body.querySelector("#loginEmail").value.trim(),
            password: body.querySelector("#loginPassword").value,
          },
        });
        await handleAuthSuccess(res, `Welcome back, ${res.user.full_name.split(" ")[0]}.`);
      } catch (err) {
        renderAuthTabs("login", notice, err.message);
      }
    });
  } else {
    body.querySelector("#registerForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const btn = body.querySelector("#regSubmitBtn");
      btn.disabled = true;
      try {
        const res = await apiFetch("/api/auth/register", {
          method: "POST",
          body: {
            full_name: body.querySelector("#regName").value.trim(),
            email: body.querySelector("#regEmail").value.trim(),
            phone: body.querySelector("#regPhone").value.trim(),
            password: body.querySelector("#regPassword").value,
          },
        });
        await handleAuthSuccess(res, "Account created. Welcome to MODAVÉ.");
      } catch (err) {
        renderAuthTabs("register", notice, err.message);
      }
    });
  }
}

async function handleAuthSuccess(res, toastMessage) {
  state.user = res.user;
  if (res.cart) {
    state.cart = res.cart;
  }
  const wishData = await apiFetch("/api/wishlist");
  state.wishlistIds = wishData.product_ids || [];
  state.wishlistProducts = wishData.products || [];
  updateHeaderBadges();
  document.dispatchEvent(new CustomEvent("modave:state-updated"));

  closeModal();
  showToast(toastMessage);

  const cb = afterAuthCallback;
  afterAuthCallback = null;
  if (typeof cb === "function") {
    cb();
  }
}

export function openProfileModal(initialTab = "profile", { onOpenOrders = null } = {}) {
  if (!state.user) {
    openAuthModal("login");
    return;
  }
  renderProfileView(initialTab, "", "", onOpenOrders);
}

function renderProfileView(activeTab, errorMsg = "", successMsg = "", onOpenOrders = null) {
  const u = state.user;
  const errorHtml = errorMsg ? `<div class="form-error">${escapeHtml(errorMsg)}</div>` : "";
  const successHtml = successMsg ? `<div class="form-success">${escapeHtml(successMsg)}</div>` : "";

  const contentHtml =
    activeTab === "profile"
      ? `
        <form id="profileForm" class="form-grid">
          <div class="form-two-col">
            <div class="field">
              <label for="profName">Full Name</label>
              <input id="profName" type="text" required minlength="2" value="${escapeHtml(u.full_name)}">
            </div>
            <div class="field">
              <label for="profEmail">Email Address (Account ID)</label>
              <input id="profEmail" type="email" value="${escapeHtml(u.email)}" disabled>
            </div>
          </div>
          <div class="field">
            <label for="profPhone">Mobile Number</label>
            <input id="profPhone" type="tel" value="${escapeHtml(u.phone)}" placeholder="10-digit Indian mobile">
          </div>
          <div class="field">
            <label for="profAddr1">Default Street Address</label>
            <input id="profAddr1" type="text" value="${escapeHtml(u.default_address_line1)}" placeholder="House / Flat / Street">
          </div>
          <div class="field">
            <label for="profAddr2">Landmark / Area (Optional)</label>
            <input id="profAddr2" type="text" value="${escapeHtml(u.default_address_line2)}" placeholder="Apartment, suite, landmark">
          </div>
          <div class="form-two-col">
            <div class="field">
              <label for="profCity">City</label>
              <input id="profCity" type="text" value="${escapeHtml(u.default_city)}">
            </div>
            <div class="field">
              <label for="profState">State</label>
              <input id="profState" type="text" value="${escapeHtml(u.default_state)}">
            </div>
          </div>
          <div class="field">
            <label for="profPin">6-Digit PIN Code</label>
            <input id="profPin" type="text" maxlength="6" value="${escapeHtml(u.default_postal_code)}" placeholder="400001">
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:space-between;margin-top:6px;">
            <button type="submit" class="primary-btn">Save Profile</button>
            <button type="button" class="secondary-btn" id="logoutBtn">Sign Out</button>
          </div>
        </form>
      `
      : `
        <form id="passwordForm" class="form-grid">
          <div class="field">
            <label for="currPass">Current Password</label>
            <input id="currPass" type="password" required>
          </div>
          <div class="field">
            <label for="newPass">New Password (min 8 chars, include letter &amp; number)</label>
            <input id="newPass" type="password" required minlength="8">
          </div>
          <div class="field">
            <label for="confirmPass">Confirm New Password</label>
            <input id="confirmPass" type="password" required minlength="8">
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:space-between;margin-top:6px;">
            <button type="submit" class="primary-btn">Update Password</button>
            <button type="button" class="secondary-btn" id="logoutBtn">Sign Out</button>
          </div>
        </form>
      `;

  const body = openModal(
    "CUSTOMER PROFILE",
    `
      <div class="tabs">
        <button type="button" class="tab-btn ${activeTab === "profile" ? "active" : ""}" data-prof-tab="profile">Profile &amp; Address</button>
        <button type="button" class="tab-btn ${activeTab === "security" ? "active" : ""}" data-prof-tab="security">Security</button>
        <button type="button" class="tab-btn" id="profOrdersTab">Order History</button>
      </div>
      ${errorHtml}
      ${successHtml}
      ${contentHtml}
    `
  );

  body.querySelectorAll("[data-prof-tab]").forEach((btn) => {
    btn.addEventListener("click", () =>
      renderProfileView(btn.dataset.profTab, "", "", onOpenOrders)
    );
  });

  body.querySelector("#profOrdersTab").addEventListener("click", () => {
    if (typeof onOpenOrders === "function") onOpenOrders();
  });

  body.querySelector("#logoutBtn").addEventListener("click", async () => {
    const res = await apiFetch("/api/auth/logout", { method: "POST" });
    state.user = null;
    state.cart = res.cart || state.cart;
    const wishData = await apiFetch("/api/wishlist");
    state.wishlistIds = wishData.product_ids || [];
    state.wishlistProducts = wishData.products || [];
    updateHeaderBadges();
    document.dispatchEvent(new CustomEvent("modave:state-updated"));
    closeModal();
    showToast("You have been signed out.");
  });

  if (activeTab === "profile") {
    body.querySelector("#profileForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const res = await apiFetch("/api/auth/profile", {
          method: "PUT",
          body: {
            full_name: body.querySelector("#profName").value.trim(),
            phone: body.querySelector("#profPhone").value.trim(),
            default_address_line1: body.querySelector("#profAddr1").value.trim(),
            default_address_line2: body.querySelector("#profAddr2").value.trim(),
            default_city: body.querySelector("#profCity").value.trim(),
            default_state: body.querySelector("#profState").value.trim(),
            default_postal_code: body.querySelector("#profPin").value.trim(),
          },
        });
        state.user = res.user;
        updateHeaderBadges();
        renderProfileView("profile", "", "Profile details updated.", onOpenOrders);
      } catch (err) {
        renderProfileView("profile", err.message, "", onOpenOrders);
      }
    });
  } else {
    body.querySelector("#passwordForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const newPassword = body.querySelector("#newPass").value;
      const confirmPassword = body.querySelector("#confirmPass").value;
      if (newPassword !== confirmPassword) {
        renderProfileView("security", "New passwords do not match.", "", onOpenOrders);
        return;
      }
      try {
        await apiFetch("/api/auth/password", {
          method: "PUT",
          body: {
            current_password: body.querySelector("#currPass").value,
            new_password: newPassword,
          },
        });
        renderProfileView("security", "", "Password changed successfully.", onOpenOrders);
      } catch (err) {
        renderProfileView("security", err.message, "", onOpenOrders);
      }
    });
  }
}
