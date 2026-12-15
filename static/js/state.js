export const state = {
  user: null,
  category: "All",
  search: "",
  sort: "featured",
  inStockOnly: false,
  products: [],
  counts: { All: 0, Men: 0, Women: 0, Kids: 0, Accessories: 0 },
  cart: {
    items: [],
    item_count: 0,
    subtotal: 0,
    shipping_fee: 0,
    tax_amount: 0,
    total_amount: 0,
    free_shipping_threshold: 2000,
    free_shipping_remaining: 2000,
  },
  wishlistIds: [],
  wishlistProducts: [],
  activeProduct: null,
};

const FALLBACK_SVG =
  "data:image/svg+xml;charset=UTF-8," +
  encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="800" viewBox="0 0 600 800">` +
      `<rect width="600" height="800" fill="#1c1c1e"/>` +
      `<rect x="24" y="24" width="552" height="752" fill="none" stroke="#d1b68b" stroke-opacity="0.35"/>` +
      `<text x="50%" y="48%" dominant-baseline="middle" text-anchor="middle" fill="#d1b68b" font-family="Georgia,serif" font-size="42" letter-spacing="8">MODAVÉ</text>` +
      `<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" fill="#b6b1a8" font-family="Arial,sans-serif" font-size="14" letter-spacing="3">CURATED COLLECTION</text>` +
      `</svg>`
  );

export function handleImageError(imgEl) {
  if (imgEl.dataset.fallbackApplied) return;
  imgEl.dataset.fallbackApplied = "1";
  imgEl.src = FALLBACK_SVG;
}

export function money(amount) {
  return "₹" + Number(amount || 0).toLocaleString("en-IN");
}

export function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

let toastTimer = null;
export function showToast(message, isError = false) {
  const el = document.getElementById("toast");
  el.textContent = message;
  el.classList.toggle("error", Boolean(isError));
  el.style.display = "block";
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    el.style.display = "none";
  }, 3000);
}

export function updateHeaderBadges() {
  const bagBtn = document.getElementById("bagBtn");
  const wishBtn = document.getElementById("wishBtn");
  const accountBtn = document.getElementById("accountBtn");

  bagBtn.textContent = `Cart (${state.cart.item_count || 0})`;
  wishBtn.textContent = `♡ Wishlist (${state.wishlistIds.length || 0})`;

  if (state.user) {
    const firstName = state.user.full_name.split(" ")[0];
    accountBtn.textContent = `Account · ${firstName}`;
  } else {
    accountBtn.textContent = "Sign In";
  }
}

export function openModal(title, html) {
  const modal = document.getElementById("appModal");
  document.getElementById("modalTitle").textContent = title;
  const body = document.getElementById("modalBody");
  body.innerHTML = html;
  if (!modal.open) {
    modal.showModal();
  }
  return body;
}

export function closeModal() {
  const modal = document.getElementById("appModal");
  if (modal.open) {
    modal.close();
  }
}

export function openDrawer() {
  const drawer = document.getElementById("cartDrawer");
  const backdrop = document.getElementById("drawerBackdrop");
  backdrop.hidden = false;
  drawer.classList.add("open");
  drawer.setAttribute("aria-hidden", "false");
}

export function closeDrawer() {
  const drawer = document.getElementById("cartDrawer");
  const backdrop = document.getElementById("drawerBackdrop");
  drawer.classList.remove("open");
  drawer.setAttribute("aria-hidden", "true");
  backdrop.hidden = true;
}
