import { apiFetch } from "./api.js";
import { openAuthModal } from "./auth.js";
import {
  closeModal,
  escapeHtml,
  money,
  openModal,
  showToast,
  state,
  updateHeaderBadges,
} from "./state.js";

export function openCheckoutModal(onOrderCompleted = null) {
  if (!state.user) {
    openAuthModal("login", {
      notice: "Sign in to proceed to checkout.",
      onSuccess: () => openCheckoutModal(onOrderCompleted),
    });
    return;
  }

  if (!state.cart.items || state.cart.items.length === 0) {
    showToast("Your shopping bag is empty.", true);
    return;
  }

  renderCheckoutForm("", onOrderCompleted);
}

function renderCheckoutForm(errorMsg = "", onOrderCompleted = null) {
  const u = state.user;
  const cart = state.cart;
  const errorHtml = errorMsg ? `<div class="form-error">${escapeHtml(errorMsg)}</div>` : "";

  const summaryItemsHtml = cart.items
    .map(
      (item) => `
        <div style="display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-bottom:1px solid var(--border);font-size:13px;">
          <div>
            <strong>${escapeHtml(item.name)}</strong> × ${item.quantity}
            <div style="color:var(--ink-muted)">${escapeHtml(item.size)} / ${escapeHtml(item.color)}</div>
          </div>
          <span>${money(item.line_total)}</span>
        </div>
      `
    )
    .join("");

  const body = openModal(
    "CHECKOUT & SHIPPING",
    `
      ${errorHtml}
      <div class="checkout-layout">
        <form id="checkoutForm" class="form-grid">
          <div class="field">
            <label for="shipName">Recipient Full Name</label>
            <input id="shipName" required minlength="2" value="${escapeHtml(u.full_name)}">
          </div>
          <div class="form-two-col">
            <div class="field">
              <label for="shipEmail">Email for Order Updates</label>
              <input id="shipEmail" type="email" required value="${escapeHtml(u.email)}">
            </div>
            <div class="field">
              <label for="shipPhone">10-Digit Mobile Number</label>
              <input id="shipPhone" type="tel" required pattern="[6-9][0-9]{9}" value="${escapeHtml(u.phone)}" placeholder="9876543210">
            </div>
          </div>
          <div class="field">
            <label for="shipLine1">Street Address</label>
            <input id="shipLine1" required minlength="6" value="${escapeHtml(u.default_address_line1)}" placeholder="House / Flat No., Building, Street">
          </div>
          <div class="field">
            <label for="shipLine2">Apartment / Landmark (Optional)</label>
            <input id="shipLine2" value="${escapeHtml(u.default_address_line2)}" placeholder="Landmark or area">
          </div>
          <div class="form-two-col">
            <div class="field">
              <label for="shipCity">City</label>
              <input id="shipCity" required minlength="2" value="${escapeHtml(u.default_city)}" placeholder="Mumbai">
            </div>
            <div class="field">
              <label for="shipState">State</label>
              <input id="shipState" required minlength="2" value="${escapeHtml(u.default_state)}" placeholder="Maharashtra">
            </div>
          </div>
          <div class="field">
            <label for="shipPin">6-Digit PIN Code</label>
            <input id="shipPin" required pattern="[0-9]{6}" maxlength="6" value="${escapeHtml(u.default_postal_code)}" placeholder="400050">
          </div>

          <div class="field">
            <label>Payment Method</label>
            <div class="payment-options">
              <label class="pay-option"><input type="radio" name="payMethod" value="COD" checked> Cash on Delivery</label>
              <label class="pay-option"><input type="radio" name="payMethod" value="UPI"> UPI (Simulated)</label>
              <label class="pay-option"><input type="radio" name="payMethod" value="CARD"> Card (Simulated)</label>
            </div>
          </div>

          <label style="display:flex;align-items:center;gap:8px;font-size:13px;color:var(--ink-muted);">
            <input type="checkbox" id="saveAddressChk" checked style="width:auto;">
            Save this shipping address to my profile
          </label>

          <button type="submit" class="primary-btn" id="placeOrderBtn">
            PLACE ORDER · ${money(cart.total_amount)}
          </button>
        </form>

        <div class="checkout-summary-card">
          <h3 style="margin-top:0;font-size:14px;letter-spacing:1.4px;color:var(--accent);">ORDER SUMMARY</h3>
          <div>${summaryItemsHtml}</div>
          <div style="margin-top:14px;display:grid;gap:6px;">
            <div class="summary-row"><span>Subtotal (${cart.item_count} item${cart.item_count === 1 ? "" : "s"})</span><span>${money(cart.subtotal)}</span></div>
            <div class="summary-row"><span>Shipping</span><span>${cart.shipping_fee === 0 ? "FREE" : money(cart.shipping_fee)}</span></div>
            <div class="summary-row"><span>Included GST (5%)</span><span>${money(cart.tax_amount)}</span></div>
            <div class="summary-row total"><span>Final Payable</span><span>${money(cart.total_amount)}</span></div>
          </div>
        </div>
      </div>
    `
  );

  body.querySelector("#checkoutForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = body.querySelector("#placeOrderBtn");
    btn.disabled = true;
    btn.textContent = "CONFIRMING ORDER...";

    const paymentMethod = body.querySelector('input[name="payMethod"]:checked')?.value || "COD";
    try {
      const res = await apiFetch("/api/orders", {
        method: "POST",
        body: {
          shipping_name: body.querySelector("#shipName").value.trim(),
          shipping_email: body.querySelector("#shipEmail").value.trim(),
          shipping_phone: body.querySelector("#shipPhone").value.trim(),
          shipping_address_line1: body.querySelector("#shipLine1").value.trim(),
          shipping_address_line2: body.querySelector("#shipLine2").value.trim(),
          shipping_city: body.querySelector("#shipCity").value.trim(),
          shipping_state: body.querySelector("#shipState").value.trim(),
          shipping_postal_code: body.querySelector("#shipPin").value.trim(),
          payment_method: paymentMethod,
          save_address: body.querySelector("#saveAddressChk").checked,
        },
      });

      const [freshCart, freshUser] = await Promise.all([
        apiFetch("/api/cart"),
        apiFetch("/api/auth/me"),
      ]);
      state.cart = freshCart;
      state.user = freshUser.user || state.user;
      updateHeaderBadges();

      if (typeof onOrderCompleted === "function") {
        onOrderCompleted();
      }
      document.dispatchEvent(new CustomEvent("modave:order-placed"));

      showOrderConfirmation(res.order);
      showToast(`Order ${res.order.order_number} confirmed!`);
    } catch (err) {
      renderCheckoutForm(err.message, onOrderCompleted);
    }
  });
}

export function showOrderConfirmation(order) {
  const itemsHtml = order.items
    .map(
      (item) => `
        <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--border);font-size:13px;">
          <span>${escapeHtml(item.product_name)} (${escapeHtml(item.size)} / ${escapeHtml(item.color)}) × ${item.quantity}</span>
          <strong>${money(item.line_total)}</strong>
        </div>
      `
    )
    .join("");

  const s = order.shipping;
  const body = openModal(
    "ORDER CONFIRMED",
    `
      <div class="form-success">
        Thank you, <strong>${escapeHtml(s.name)}</strong>. Your MODAVÉ order has been confirmed.
      </div>
      <div class="order-card">
        <div class="order-head">
          <div>
            <strong>Order #${escapeHtml(order.order_number)}</strong>
            <div style="font-size:12px;color:var(--ink-muted)">Placed on ${escapeHtml(order.created_at)}</div>
          </div>
          <span class="status-badge">${escapeHtml(order.status)}</span>
        </div>
        <p style="margin:6px 0;font-size:13px;color:var(--ink-muted);">
          <strong>Deliver To:</strong> ${escapeHtml(s.address_line1)}${s.address_line2 ? ", " + escapeHtml(s.address_line2) : ""},
          ${escapeHtml(s.city)}, ${escapeHtml(s.state)} – ${escapeHtml(s.postal_code)} · ${escapeHtml(s.phone)}
        </p>
        <p style="margin:6px 0 12px;font-size:13px;color:var(--ink-muted);">
          <strong>Payment:</strong> ${escapeHtml(order.payment_method)} (${escapeHtml(order.payment_status)})
        </p>
        ${itemsHtml}
        <div style="margin-top:12px;display:grid;gap:4px;">
          <div class="summary-row"><span>Subtotal</span><span>${money(order.subtotal)}</span></div>
          <div class="summary-row"><span>Shipping</span><span>${order.shipping_fee === 0 ? "FREE" : money(order.shipping_fee)}</span></div>
          <div class="summary-row"><span>Included GST (5%)</span><span>${money(order.tax_amount)}</span></div>
          <div class="summary-row total"><span>Total Paid</span><span>${money(order.total_amount)}</span></div>
        </div>
      </div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <button type="button" class="primary-btn" id="viewHistoryAfterOrderBtn">View Order History</button>
        <button type="button" class="secondary-btn" id="printOrderBtn">Print Receipt</button>
        <button type="button" class="secondary-btn" id="continueShopAfterOrderBtn">Continue Shopping</button>
      </div>
    `
  );

  body.querySelector("#viewHistoryAfterOrderBtn").addEventListener("click", openOrderHistoryModal);
  body.querySelector("#printOrderBtn").addEventListener("click", () => window.print());
  body.querySelector("#continueShopAfterOrderBtn").addEventListener("click", closeModal);
}

export async function openOrderHistoryModal() {
  if (!state.user) {
    openAuthModal("login", {
      notice: "Sign in to view your MODAVÉ order history.",
      onSuccess: openOrderHistoryModal,
    });
    return;
  }

  const body = openModal("ORDER HISTORY", `<p style="color:var(--ink-muted)">Loading your orders...</p>`);
  try {
    const data = await apiFetch("/api/orders");
    const orders = data.orders || [];

    if (!orders.length) {
      body.innerHTML = `<p style="color:var(--ink-muted)">You have not placed any orders yet.</p>`;
      return;
    }

    body.innerHTML = orders
      .map((order) => {
        const itemsHtml = order.items
          .map(
            (i) =>
              `<div style="display:flex;justify-content:space-between;font-size:13px;padding:4px 0;">
                <span>${escapeHtml(i.product_name)} (${escapeHtml(i.size)} / ${escapeHtml(i.color)}) × ${i.quantity}</span>
                <span>${money(i.line_total)}</span>
              </div>`
          )
          .join("");

        return `
          <div class="order-card">
            <div class="order-head">
              <div>
                <strong>${escapeHtml(order.order_number)}</strong>
                <div style="font-size:12px;color:var(--ink-muted)">${escapeHtml(order.created_at)} · ${escapeHtml(order.payment_method)}</div>
              </div>
              <div style="display:flex;align-items:center;gap:10px;">
                <span class="status-badge">${escapeHtml(order.status)}</span>
                <strong style="color:var(--accent)">${money(order.total_amount)}</strong>
              </div>
            </div>
            ${itemsHtml}
            <div style="margin-top:8px;padding-top:8px;border-top:1px solid var(--border);font-size:12px;color:var(--ink-muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;">
              <span>Ship to: ${escapeHtml(order.shipping.city)}, ${escapeHtml(order.shipping.state)} ${escapeHtml(order.shipping.postal_code)}</span>
              <span>Subtotal ${money(order.subtotal)} · Shipping ${order.shipping_fee === 0 ? "FREE" : money(order.shipping_fee)}</span>
            </div>
          </div>
        `;
      })
      .join("");
  } catch (err) {
    body.innerHTML = `<div class="form-error">${escapeHtml(err.message)}</div>`;
  }
}
