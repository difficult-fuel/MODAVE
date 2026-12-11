import { apiFetch } from "./api.js";
import { toggleWishlist } from "./catalog.js";
import {
  escapeHtml,
  handleImageError,
  money,
  openDrawer,
  showToast,
  state,
  updateHeaderBadges,
} from "./state.js";

let selectedColor = null;
let selectedSize = null;
let selectedQty = 1;
let activeImageIndex = 0;

export async function showProductDetail(identifier, { pushHistory = true, onBack = null } = {}) {
  try {
    const data = await apiFetch(`/api/products/${encodeURIComponent(identifier)}`);
    const product = data.product;
    state.activeProduct = product;

    const firstInStockColor = product.colors.find((c) => c.has_stock);
    selectedColor = firstInStockColor ? firstInStockColor.name : product.colors[0]?.name || null;
    selectedSize = null;
    selectedQty = 1;
    activeImageIndex = 0;

    if (pushHistory) {
      window.history.pushState({ productSlug: product.slug }, "", `/product/${product.slug}`);
    }

    document.getElementById("catalogView").hidden = true;
    const view = document.getElementById("productDetailView");
    view.hidden = false;
    renderProductDetailView(onBack);
    window.scrollTo(0, 0);
  } catch (err) {
    showToast(err.message || "Unable to load product.", true);
    if (typeof onBack === "function") onBack();
  }
}

export function hideProductDetail({ pushHistory = true } = {}) {
  state.activeProduct = null;
  document.getElementById("productDetailView").hidden = true;
  document.getElementById("catalogView").hidden = false;
  if (pushHistory && window.location.pathname !== "/") {
    window.history.pushState({}, "", "/");
  }
}

function getSelectedVariant(product) {
  if (!selectedColor || !selectedSize) return null;
  return (
    product.variants.find((v) => v.color === selectedColor && v.size === selectedSize) || null
  );
}

function getInBagQuantity(variantId) {
  const item = state.cart.items.find((x) => x.variant_id === variantId);
  return item ? item.quantity : 0;
}

function renderProductDetailView(onBack) {
  const product = state.activeProduct;
  if (!product) return;

  const view = document.getElementById("productDetailView");
  const wished = state.wishlistIds.includes(product.id);
  const activeVariant = getSelectedVariant(product);
  const inBag = activeVariant ? getInBagQuantity(activeVariant.id) : 0;
  const maxAddable = activeVariant ? Math.max(0, activeVariant.stock - inBag) : 0;
  const gallery =
    product.gallery_images && product.gallery_images.length
      ? product.gallery_images
      : [product.image_url];
  const mainImage = gallery[activeImageIndex] || product.image_url;

  if (activeVariant && selectedQty > Math.max(1, maxAddable)) {
    selectedQty = Math.max(1, maxAddable);
  }

  let stockNote = `${product.total_stock} units available across variants`;
  let stockClass = product.total_stock > 0 ? "in" : "out";
  if (activeVariant) {
    if (activeVariant.stock === 0) {
      stockNote = `Out of stock in ${activeVariant.size} / ${activeVariant.color}`;
      stockClass = "out";
    } else if (maxAddable === 0) {
      stockNote = `All ${activeVariant.stock} available unit(s) are already in your bag`;
      stockClass = "low";
    } else if (activeVariant.stock <= 4) {
      stockNote = `Only ${activeVariant.stock} left in ${activeVariant.size} / ${activeVariant.color}`;
      stockClass = "low";
    } else {
      stockNote = `${activeVariant.stock} in stock · Ready to ship`;
      stockClass = "in";
    }
  }

  const originalHtml = product.original_price
    ? `<span class="price-original" style="font-size:17px">${money(product.original_price)}</span>`
    : "";

  const thumbsHtml =
    gallery.length > 1
      ? `<div class="detail-thumbs">
          ${gallery
            .map(
              (url, idx) => `
              <button
                type="button"
                class="thumb-btn ${idx === activeImageIndex ? "active" : ""}"
                data-thumb-idx="${idx}"
                aria-label="View angle ${idx + 1}"
              >
                <img src="${escapeHtml(url)}" alt="${escapeHtml(product.name)} view ${idx + 1}">
              </button>
            `
            )
            .join("")}
        </div>`
      : "";

  const colorsHtml = product.colors
    .map((c) => {
      const active = selectedColor === c.name ? "active" : "";
      const soldLabel = c.has_stock ? "" : " (Sold Out)";
      return `
        <button
          type="button"
          class="swatch-btn ${active}"
          data-select-color="${escapeHtml(c.name)}"
          ${!c.has_stock ? "disabled" : ""}
        >
          <span class="swatch-dot" style="background:${escapeHtml(c.hex)}"></span>
          <span>${escapeHtml(c.name)}${soldLabel}</span>
        </button>
      `;
    })
    .join("");

  const sizesHtml = product.sizes
    .map((size) => {
      const variantForColor = product.variants.find(
        (v) => v.size === size && v.color === selectedColor
      );
      const available = variantForColor ? variantForColor.stock > 0 : false;
      const active = selectedSize === size ? "active" : "";
      return `
        <button
          type="button"
          class="size-btn ${active} ${available ? "" : "unavailable"}"
          data-select-size="${escapeHtml(size)}"
          ${available ? "" : "disabled"}
        >${escapeHtml(size)}</button>
      `;
    })
    .join("");

  const canAdd =
    Boolean(activeVariant) && activeVariant.stock > 0 && maxAddable > 0 && selectedQty >= 1;

  view.innerHTML = `
    <div class="detail-breadcrumb">
      <button type="button" class="secondary-btn" id="backToCatalogBtn">← Back to ${escapeHtml(product.category)} Collection</button>
      <span class="detail-sku">SKU: ${escapeHtml(activeVariant ? activeVariant.sku_variant : product.sku)}</span>
    </div>

    <div class="detail-layout">
      <div class="detail-gallery-wrap">
        <div class="detail-gallery">
          <img id="detailMainImage" src="${escapeHtml(mainImage)}" alt="${escapeHtml(product.name)}">
        </div>
        ${thumbsHtml}
      </div>

      <div class="detail-panel">
        <span class="eyebrow">${escapeHtml(product.category)}${product.badge ? " · " + escapeHtml(product.badge) : ""}</span>
        <h1>${escapeHtml(product.name)}</h1>
        <div class="price-row" style="margin:12px 0;">
          <span class="price-current" style="font-size:22px">${money(product.price)}</span>
          ${originalHtml}
          <span style="color:var(--ink-muted);font-size:12px;">MRP incl. of all taxes</span>
        </div>
        <p style="color:var(--ink-muted);margin:10px 0 14px;">${escapeHtml(product.short_description)}</p>
        <span class="stock-pill ${stockClass}" id="variantStockNote">${escapeHtml(stockNote)}</span>

        <div class="variant-group">
          <div class="variant-label">
            <span>Colour</span>
            <span>${escapeHtml(selectedColor || "Select colour")}</span>
          </div>
          <div class="swatch-row">${colorsHtml}</div>
        </div>

        <div class="variant-group">
          <div class="variant-label">
            <span>Size</span>
            <span>${escapeHtml(selectedSize || "Please select a size")}</span>
          </div>
          <div class="size-row">${sizesHtml}</div>
        </div>

        <div class="variant-group">
          <div class="variant-label">
            <span>Quantity</span>
            ${activeVariant ? `<span>Max ${maxAddable} more</span>` : ""}
          </div>
          <div class="qty-control">
            <button type="button" id="qtyDecBtn" aria-label="Decrease quantity">−</button>
            <span id="qtyValue">${selectedQty}</span>
            <button type="button" id="qtyIncBtn" aria-label="Increase quantity">+</button>
          </div>
        </div>

        <div id="variantSelectionError" class="form-error" hidden></div>

        <div class="detail-cta-row">
          <button type="button" class="primary-btn" id="addToBagBtn" ${activeVariant && maxAddable === 0 ? "disabled" : ""}>
            ${activeVariant && maxAddable === 0 ? "BAG STOCK LIMIT REACHED" : "ADD TO BAG"}
          </button>
          <button type="button" class="secondary-btn" id="detailWishBtn">
            ${wished ? "♥ Saved in Wishlist" : "♡ Save to Wishlist"}
          </button>
        </div>

        <div class="detail-specs">
          <div class="spec-block">
            <h4>Product Details</h4>
            <p>${escapeHtml(product.description)}</p>
          </div>
          <div class="spec-block">
            <h4>Fabric &amp; Care</h4>
            <p>${escapeHtml(product.fabric_care)}</p>
          </div>
          <div class="spec-block">
            <h4>Fit &amp; Measurements</h4>
            <p>${escapeHtml(product.fit_notes)}</p>
          </div>
        </div>
      </div>
    </div>
  `;

  view.querySelectorAll("img").forEach((img) => {
    img.addEventListener("error", () => handleImageError(img));
  });

  view.querySelectorAll("[data-thumb-idx]").forEach((btn) => {
    btn.addEventListener("click", () => {
      activeImageIndex = Number(btn.dataset.thumbIdx);
      renderProductDetailView(onBack);
    });
  });

  view.querySelector("#backToCatalogBtn").addEventListener("click", () => {
    hideProductDetail({ pushHistory: true });
    if (typeof onBack === "function") onBack(product.category);
  });

  view.querySelectorAll("[data-select-color]").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectedColor = btn.dataset.selectColor;
      if (selectedSize) {
        const match = product.variants.find(
          (v) => v.color === selectedColor && v.size === selectedSize && v.stock > 0
        );
        if (!match) selectedSize = null;
      }
      selectedQty = 1;
      renderProductDetailView(onBack);
    });
  });

  view.querySelectorAll("[data-select-size]").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectedSize = btn.dataset.selectSize;
      selectedQty = 1;
      renderProductDetailView(onBack);
    });
  });

  view.querySelector("#qtyDecBtn").addEventListener("click", () => {
    if (selectedQty > 1) {
      selectedQty -= 1;
      view.querySelector("#qtyValue").textContent = String(selectedQty);
    }
  });

  view.querySelector("#qtyIncBtn").addEventListener("click", () => {
    const limit = activeVariant ? Math.max(1, maxAddable) : 10;
    if (selectedQty < limit) {
      selectedQty += 1;
      view.querySelector("#qtyValue").textContent = String(selectedQty);
    } else {
      showToast("Maximum available stock reached for this variant.", true);
    }
  });

  view.querySelector("#detailWishBtn").addEventListener("click", async () => {
    await toggleWishlist(product.id, (slug) => showProductDetail(slug, { onBack }));
    renderProductDetailView(onBack);
  });

  view.querySelector("#addToBagBtn").addEventListener("click", async () => {
    const errBox = view.querySelector("#variantSelectionError");
    if (!selectedColor || !selectedSize) {
      errBox.textContent = "Please select an available colour and size before adding to your bag.";
      errBox.hidden = false;
      return;
    }
    if (!canAdd) {
      errBox.textContent = "This variant is unavailable or already at its stock limit in your bag.";
      errBox.hidden = false;
      return;
    }

    const addBtn = view.querySelector("#addToBagBtn");
    addBtn.disabled = true;
    try {
      const updatedCart = await apiFetch("/api/cart/items", {
        method: "POST",
        body: {
          variant_id: activeVariant.id,
          quantity: selectedQty,
        },
      });
      state.cart = updatedCart;
      updateHeaderBadges();
      document.dispatchEvent(new CustomEvent("modave:cart-updated"));
      showToast(`${product.name} (${selectedSize} / ${selectedColor}) added to bag.`);
      openDrawer();
      renderProductDetailView(onBack);
    } catch (err) {
      errBox.textContent = err.message;
      errBox.hidden = false;
      addBtn.disabled = false;
    }
  });
}
