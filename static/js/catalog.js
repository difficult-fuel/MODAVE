import { apiFetch } from "./api.js";
import { addVariantToCart } from "./cart.js";
import {
  closeModal,
  escapeHtml,
  handleImageError,
  money,
  openModal,
  showToast,
  state,
  updateHeaderBadges,
} from "./state.js";

const cardSelectedColor = {};

const CATEGORIES = ["All", "Men", "Women", "Kids", "Accessories"];

const HERO_META = {
  All: {
    eyebrow: "CURATED SEASONAL EDIT",
    headline: "THE NEW STANDARD.",
    image:
      "https://images.unsplash.com/photo-1441986300917-64674bd600d8?auto=format&fit=crop&w=1400&q=80",
  },
  Men: {
    eyebrow: "MENSWEAR ATELIER",
    headline: "EFFORTLESS ESSENTIALS.",
    image: "/static/images/linen-resort-shirt.webp",
  },
  Women: {
    eyebrow: "WOMENSWEAR COLLECTION",
    headline: "A NEW EXPRESSION.",
    image:
      "https://images.unsplash.com/photo-1539109136881-3be0616acf4b?auto=format&fit=crop&w=1400&q=80",
  },
  Kids: {
    eyebrow: "JUNIOR WARDROBE",
    headline: "LITTLE ADVENTURES.",
    image:
      "https://images.unsplash.com/photo-1519238263530-99bdd11df2ea?auto=format&fit=crop&w=1400&q=80",
  },
  Accessories: {
    eyebrow: "OBJECTS & LEATHER",
    headline: "THE FINISHING TOUCH.",
    image:
      "https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=1400&q=80",
  },
};

const COLLECTION_TILES = [
  {
    cat: "Men",
    subtitle: "Tailored & Relaxed",
    image: "/static/images/limited-bomber-jacket.webp",
  },
  {
    cat: "Women",
    subtitle: "Fluid Silhouettes",
    image:
      "https://images.unsplash.com/photo-1539533018447-63fcce2678e3?auto=format&fit=crop&w=900&q=80",
  },
  {
    cat: "Kids",
    subtitle: "Organic Playwear",
    image:
      "https://images.unsplash.com/photo-1503919005314-30d93d07d823?auto=format&fit=crop&w=900&q=80",
  },
  {
    cat: "Accessories",
    subtitle: "Leather & Eyewear",
    image:
      "https://images.unsplash.com/photo-1524805444758-089113d48a6d?auto=format&fit=crop&w=900&q=80",
  },
];

export function renderNavigation(onSelectCategory) {
  const nav = document.getElementById("categoryNav");
  const foot = document.getElementById("footerNav");

  nav.innerHTML = CATEGORIES.map((cat) => {
    const label = cat === "All" ? "New In" : cat;
    const count = state.counts[cat] ?? "";
    const active = state.category === cat ? "active" : "";
    return `<button type="button" class="${active}" data-cat="${cat}">${label}<span class="nav-count">${count}</span></button>`;
  }).join("");

  foot.innerHTML = CATEGORIES.slice(1)
    .map((cat) => `<button type="button" data-cat="${cat}">${cat}</button>`)
    .join("");

  nav.querySelectorAll("[data-cat]").forEach((btn) =>
    btn.addEventListener("click", () => onSelectCategory(btn.dataset.cat))
  );
  foot.querySelectorAll("[data-cat]").forEach((btn) =>
    btn.addEventListener("click", () => onSelectCategory(btn.dataset.cat))
  );

  renderCollectionStrip(onSelectCategory);
}

function renderCollectionStrip(onSelectCategory) {
  const strip = document.getElementById("collectionStrip");
  const grid = document.getElementById("collectionStripGrid");
  const showStrip = state.category === "All" && !state.search.trim();
  strip.hidden = !showStrip;
  if (!showStrip) return;

  grid.innerHTML = COLLECTION_TILES.map((tile) => {
    const count = state.counts[tile.cat] ?? 6;
    return `
      <button type="button" class="strip-card" data-strip-cat="${tile.cat}">
        <img src="${escapeHtml(tile.image)}" alt="${escapeHtml(tile.cat)} Collection" loading="lazy">
        <div class="strip-overlay">
          <span>${escapeHtml(tile.subtitle)} · ${count} Pieces</span>
          <strong>${escapeHtml(tile.cat)}</strong>
        </div>
      </button>
    `;
  }).join("");

  grid.querySelectorAll("img").forEach((img) => {
    img.addEventListener("error", () => handleImageError(img));
  });

  grid.querySelectorAll("[data-strip-cat]").forEach((btn) => {
    btn.addEventListener("click", () => {
      onSelectCategory(btn.dataset.stripCat);
      document.getElementById("shopSection").scrollIntoView({ behavior: "smooth" });
    });
  });
}

export function updateHeroAndHeading() {
  const meta = HERO_META[state.category] || HERO_META.All;
  document.getElementById("heroEyebrow").textContent = meta.eyebrow;
  document.getElementById("heroHeadline").textContent = meta.headline;
  document.getElementById("catalogHeading").textContent =
    state.category === "All" ? "CURATED ARCHIVE" : `${state.category.toUpperCase()} COLLECTION`;

  const hero = document.getElementById("heroSection");
  hero.style.backgroundImage = `url('${meta.image}')`;
}

export async function loadProducts(onOpenProduct) {
  const params = new URLSearchParams();
  if (state.category !== "All") params.set("category", state.category);
  if (state.search.trim()) params.set("q", state.search.trim());
  if (state.sort) params.set("sort", state.sort);
  if (state.inStockOnly) params.set("in_stock", "1");

  const data = await apiFetch(`/api/products?${params.toString()}`);
  state.products = data.products || [];
  state.counts = data.counts || state.counts;
  renderProducts(onOpenProduct);
}

export function renderProducts(onOpenProduct) {
  const grid = document.getElementById("productsGrid");
  const countLabel = document.getElementById("resultCount");
  countLabel.textContent = `${state.products.length} piece${state.products.length === 1 ? "" : "s"}`;

  if (!state.products.length) {
    grid.innerHTML = `
      <div class="empty-state">
        <h3>No matching pieces found</h3>
        <p style="color:var(--ink-muted)">Try clearing your search filter or exploring another collection.</p>
        <button type="button" class="secondary-btn" id="resetFiltersBtn">Reset Filters</button>
      </div>
    `;
    grid.querySelector("#resetFiltersBtn").addEventListener("click", () => {
      document.dispatchEvent(new CustomEvent("modave:reset-filters"));
    });
    return;
  }

  grid.innerHTML = state.products
    .map((p) => {
      const wished = state.wishlistIds.includes(p.id);
      const stockClass =
        p.total_stock <= 0 ? "out" : p.total_stock <= 10 ? "low" : "in";
      const badgeHtml = p.badge
        ? `<span class="product-badge">${escapeHtml(p.badge)}</span>`
        : "";
      const originalHtml = p.original_price
        ? `<span class="price-original">${money(p.original_price)}</span>`
        : "";
      const secondaryImg =
        p.gallery_images && p.gallery_images.length > 1 ? p.gallery_images[1] : null;
      const secondaryHtml = secondaryImg
        ? `<img class="img-secondary" src="${escapeHtml(secondaryImg)}" alt="${escapeHtml(p.name)} alternate view" loading="lazy">`
        : "";

      const variants = p.variants || [];
      if (!cardSelectedColor[p.id]) {
        const firstInStock = variants.find((v) => v.stock > 0);
        cardSelectedColor[p.id] = firstInStock
          ? firstInStock.color
          : p.colors?.[0]?.name || "";
      }
      const activeColor = cardSelectedColor[p.id];
      const colorVariants = variants.filter((v) => v.color === activeColor);
      const defaultVariant =
        colorVariants.find((v) => v.stock > 0) || variants.find((v) => v.stock > 0) || null;

      const swatchesHtml = (p.colors || [])
        .slice(0, 4)
        .map((c) => {
          const isActive = c.name === activeColor ? "active" : "";
          return `<button type="button" class="card-swatch-dot ${isActive}" data-card-color="${escapeHtml(c.name)}" data-product-id="${p.id}" title="${escapeHtml(c.name)}" style="background:${escapeHtml(c.hex)}" aria-label="Select colour ${escapeHtml(c.name)}"></button>`;
        })
        .join("");

      const quickSizesHtml = colorVariants.length
        ? colorVariants
            .map(
              (v) =>
                `<button type="button" class="quick-size-btn" data-quick-add="${v.id}" data-quick-label="${escapeHtml(p.name)} (${escapeHtml(v.size)} / ${escapeHtml(v.color)})" ${v.stock <= 0 ? "disabled" : ""}>${escapeHtml(v.size)}</button>`
            )
            .join("")
        : "";

      return `
        <article class="product-card" data-slug="${escapeHtml(p.slug)}" data-card-id="${p.id}">
          <div class="product-media" data-open-product="${escapeHtml(p.slug)}">
            <img class="img-primary" src="${escapeHtml(p.image_url)}" alt="${escapeHtml(p.name)}" loading="lazy">
            ${secondaryHtml}
            ${badgeHtml}
            ${
              quickSizesHtml
                ? `<div class="quick-add-bar" data-stop-nav="1">
                    <span class="quick-add-label">Quick Add · ${escapeHtml(activeColor)}</span>
                    <div class="quick-size-list">${quickSizesHtml}</div>
                  </div>`
                : `<div class="quick-explore">View Piece</div>`
            }
          </div>
          <button
            type="button"
            class="wish-icon-btn ${wished ? "active" : ""}"
            data-toggle-wish="${p.id}"
            aria-label="Toggle wishlist for ${escapeHtml(p.name)}"
          >${wished ? "♥" : "♡"}</button>
          <div class="product-info">
            <div class="card-meta-row">
              <span class="product-cat" data-open-product="${escapeHtml(p.slug)}">${escapeHtml(p.category)}</span>
              <span class="card-swatches">${swatchesHtml}</span>
            </div>
            <h3 class="product-title" data-open-product="${escapeHtml(p.slug)}">${escapeHtml(p.name)}</h3>
            <div class="card-bottom-row" data-open-product="${escapeHtml(p.slug)}">
              <div class="price-row">
                <span class="price-current">${money(p.price)}</span>
                ${originalHtml}
              </div>
              <span class="stock-dot-label ${stockClass}">● ${escapeHtml(p.stock_status)}</span>
            </div>
            <button
              type="button"
              class="card-add-btn"
              data-card-add="${defaultVariant ? defaultVariant.id : ""}"
              data-quick-label="${defaultVariant ? `${escapeHtml(p.name)} (${escapeHtml(defaultVariant.size)} / ${escapeHtml(defaultVariant.color)})` : ""}"
              ${!defaultVariant ? "disabled" : ""}
            >${defaultVariant ? "Add to Cart" : "Sold Out"}</button>
          </div>
        </article>
      `;
    })
    .join("");

  grid.querySelectorAll("img").forEach((img) => {
    img.addEventListener("error", () => handleImageError(img));
  });

  grid.querySelectorAll("[data-stop-nav]").forEach((el) => {
    el.addEventListener("click", (e) => e.stopPropagation());
  });

  grid.querySelectorAll("[data-open-product]").forEach((el) => {
    el.addEventListener("click", () => onOpenProduct(el.dataset.openProduct));
  });

  grid.querySelectorAll("[data-card-color]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      cardSelectedColor[Number(btn.dataset.productId)] = btn.dataset.cardColor;
      renderProducts(onOpenProduct);
    });
  });

  grid.querySelectorAll("[data-quick-add], [data-card-add]").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const variantId = Number(btn.dataset.quickAdd || btn.dataset.cardAdd);
      if (!variantId) return;
      const originalText = btn.textContent;
      btn.disabled = true;
      try {
        await addVariantToCart(variantId, 1, btn.dataset.quickLabel || "");
      } catch (err) {
        showToast(err.message, true);
      } finally {
        btn.disabled = false;
        btn.textContent = originalText;
      }
    });
  });

  grid.querySelectorAll("[data-toggle-wish]").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      await toggleWishlist(Number(btn.dataset.toggleWish), onOpenProduct);
    });
  });
}

export async function refreshWishlist() {
  const data = await apiFetch("/api/wishlist");
  state.wishlistIds = data.product_ids || [];
  state.wishlistProducts = data.products || [];
  updateHeaderBadges();
}

export async function toggleWishlist(productId, onOpenProduct) {
  try {
    const data = await apiFetch("/api/wishlist/toggle", {
      method: "POST",
      body: { product_id: productId },
    });
    state.wishlistIds = data.product_ids || [];
    state.wishlistProducts = data.products || [];
    updateHeaderBadges();
    renderProducts(onOpenProduct);
    showToast(data.added ? "Saved to wishlist." : "Removed from wishlist.");
    return data.added;
  } catch (err) {
    showToast(err.message, true);
    return false;
  }
}

export function openWishlistModal(onOpenProduct) {
  if (!state.wishlistProducts.length) {
    openModal(
      "WISHLIST",
      `<p style="color:var(--ink-muted)">Your wishlist is currently empty. Tap the heart icon on any piece to save it here.</p>`
    );
    return;
  }

  const body = openModal(
    "WISHLIST",
    state.wishlistProducts
      .map(
        (p) => `
          <div class="cart-line">
            <img src="${escapeHtml(p.image_url)}" alt="${escapeHtml(p.name)}">
            <div>
              <div style="display:flex;justify-content:space-between;gap:10px;">
                <strong>${escapeHtml(p.name)}</strong>
                <span style="color:var(--accent)">${money(p.price)}</span>
              </div>
              <p style="margin:4px 0;color:var(--ink-muted);font-size:13px">${escapeHtml(p.category)} · ${p.total_stock > 0 ? "In stock" : "Out of stock"}</p>
              <div style="display:flex;gap:10px;margin-top:8px;">
                <button type="button" class="secondary-btn" data-wish-view="${escapeHtml(p.slug)}">Select Variant</button>
                <button type="button" class="text-danger-btn" data-wish-remove="${p.id}">Remove</button>
              </div>
            </div>
          </div>
        `
      )
      .join("")
  );

  body.querySelectorAll("img").forEach((img) => {
    img.addEventListener("error", () => handleImageError(img));
  });

  body.querySelectorAll("[data-wish-view]").forEach((btn) => {
    btn.addEventListener("click", () => {
      closeModal();
      onOpenProduct(btn.dataset.wishView);
    });
  });

  body.querySelectorAll("[data-wish-remove]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await toggleWishlist(Number(btn.dataset.wishRemove), onOpenProduct);
      openWishlistModal(onOpenProduct);
    });
  });
}
