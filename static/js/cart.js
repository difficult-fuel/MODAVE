import { apiFetch } from "./api.js";
import { openAuthModal } from "./auth.js";
import {
  closeDrawer,
  escapeHtml,
  handleImageError,
  money,
  openDrawer,
  showToast,
  state,
  updateHeaderBadges,
} from "./state.js";

let checkoutHandler = null;

export async function refreshCart() {
  const data = await apiFetch("/api/cart");
  state.cart = data;
  updateHeaderBadges();
  renderCartDrawer();
}

export async function addVariantToCart(variantId, quantity = 1, label = "", { openCart = true } = {}) {
  const updatedCart = await apiFetch("/api/cart/items", {
    method: "POST",
    body: {
      variant_id: variantId,
      quantity,
    },
  });
  state.cart = updatedCart;
  updateHeaderBadges();
  renderCartDrawer();
  document.dispatchEvent(new CustomEvent("modave:cart-updated"));
  showToast(label ? `${label} added to cart.` : "Added to cart.");
  if (openCart) {
    openDrawer();
  }
  return updatedCart;
}

export function openCartDrawer(onProceedCheckout) {
  if (typeof onProceedCheckout === "function") {
    checkoutHandler = onProceedCheckout;
  }
  renderCartDrawer(checkoutHandler);
  openDrawer();
}

export function renderCartDrawer(onProceedCheckout = null) {
  if (typeof onProceedCheckout === "function") {
    checkoutHandler = onProceedCheckout;
  }
  const activeCheckoutHandler = checkoutHandler;
  const body = document.getElementById("cartDrawerBody");
  const cart = state.cart;

  if (!cart.items || cart.items.length === 0) {
    body.innerHTML = `
      <div style="text-align:center;padding:48px 12px;">
        <p style="color:var(--ink-muted);margin-bottom:18px;">Your shopping cart is currently empty.</p>
        <button type="button" class="primary-btn" id="continueShoppingBtn">Explore Collection</button>
      </div>
    `;
    body.querySelector("#continueShoppingBtn").addEventListener("click", closeDrawer);
    return;
  }

  const threshold = cart.free_shipping_threshold || 2000;
  const pct = Math.min(100, Math.round((cart.subtotal / threshold) * 100));
  const meterText =
    cart.free_shipping_remaining > 0
      ? `Add <strong>${money(cart.free_shipping_remaining)}</strong> more for complimentary express shipping`
      : `<strong style="color:var(--success)">Complimentary express shipping unlocked</strong>`;

  const itemsHtml = cart.items
    .map(
      (item) => `
        <div class="cart-line" data-cart-item-id="${item.id}">
          <img src="${escapeHtml(item.image_url)}" alt="${escapeHtml(item.name)}">
          <div>
            <div style="display:flex;justify-content:space-between;gap:8px;">
              <strong>${escapeHtml(item.name)}</strong>
              <span style="color:var(--accent);font-weight:600">${money(item.line_total)}</span>
            </div>
            <p style="margin:3px 0;color:var(--ink-muted);font-size:13px;">
              ${escapeHtml(item.size)} / ${escapeHtml(item.color)} · ${money(item.unit_price)} each
            </p>
            ${
              !item.stock_ok
                ? `<p style="margin:3px 0;color:var(--danger);font-size:12px;">Only ${item.available_stock} left in stock</p>`
                : ""
            }
            <div class="cart-line-actions">
              <div class="qty-control">
                <button type="button" data-cart-qty="${item.id}" data-delta="-1" aria-label="Decrease quantity">−</button>
                <span>${item.quantity}</span>
                <button
                  type="button"
                  data-cart-qty="${item.id}"
                  data-delta="1"
                  ${item.quantity >= item.available_stock ? "disabled" : ""}
                  aria-label="Increase quantity"
                >+</button>
              </div>
              <button type="button" class="text-danger-btn" data-cart-remove="${item.id}">Remove</button>
            </div>
          </div>
        </div>
      `
    )
    .join("");

  body.innerHTML = `
    <div class="shipping-meter">
      <div>${meterText}</div>
      <div class="meter-track"><div class="meter-fill" style="width:${pct}%"></div></div>
    </div>

    <div>${itemsHtml}</div>

    <div class="summary-box">
      <div class="summary-row"><span>Subtotal</span><span>${money(cart.subtotal)}</span></div>
      <div class="summary-row"><span>Shipping</span><span>${cart.shipping_fee === 0 ? "FREE" : money(cart.shipping_fee)}</span></div>
      <div class="summary-row"><span>Included GST (5%)</span><span>${money(cart.tax_amount)}</span></div>
      <div class="summary-row total"><span>Total Payable</span><span>${money(cart.total_amount)}</span></div>
      <button type="button" class="primary-btn" id="drawerCheckoutBtn" style="margin-top:8px;">PROCEED TO CHECKOUT</button>
    </div>
  `;

  body.querySelectorAll("img").forEach((img) => {
    img.addEventListener("error", () => handleImageError(img));
  });

  body.querySelectorAll("[data-cart-qty]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = Number(btn.dataset.cartQty);
      const delta = Number(btn.dataset.delta);
      const item = state.cart.items.find((x) => x.id === id);
      if (!item) return;
      try {
        const updated = await apiFetch(`/api/cart/items/${id}`, {
          method: "PATCH",
          body: { quantity: item.quantity + delta },
        });
        state.cart = updated;
        updateHeaderBadges();
        renderCartDrawer(activeCheckoutHandler);
      } catch (err) {
        showToast(err.message, true);
      }
    });
  });

  body.querySelectorAll("[data-cart-remove]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = Number(btn.dataset.cartRemove);
      try {
        const updated = await apiFetch(`/api/cart/items/${id}`, { method: "DELETE" });
        state.cart = updated;
        updateHeaderBadges();
        renderCartDrawer(activeCheckoutHandler);
        showToast("Item removed from cart.");
      } catch (err) {
        showToast(err.message, true);
      }
    });
  });

  body.querySelector("#drawerCheckoutBtn").addEventListener("click", () => {
    closeDrawer();
    const launchCheckout = () => {
      if (typeof activeCheckoutHandler === "function") {
        activeCheckoutHandler();
      } else {
        document.dispatchEvent(new CustomEvent("modave:open-checkout"));
      }
    };

    if (!state.user) {
      openAuthModal("login", {
        notice: "Please sign in or create an account to complete your order — your bag items will be kept.",
        onSuccess: launchCheckout,
      });
    } else {
      launchCheckout();
    }
  });
}
