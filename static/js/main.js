import { openAuthModal, openProfileModal, refreshAuth } from "./auth.js";
import { openCartDrawer, refreshCart } from "./cart.js";
import {
  loadProducts,
  openWishlistModal,
  refreshWishlist,
  renderNavigation,
  updateHeroAndHeading,
} from "./catalog.js";
import { openCheckoutModal, openOrderHistoryModal } from "./checkout.js";
import { hideProductDetail, showProductDetail } from "./product.js";
import { closeDrawer, closeModal, state } from "./state.js";

let searchDebounce = null;

async function selectCategory(cat) {
  state.category = cat;
  hideProductDetail({ pushHistory: true });
  updateHeroAndHeading();
  renderNavigation(selectCategory);
  await loadProducts(openProduct);
  renderNavigation(selectCategory);
  window.scrollTo(0, 0);
}

function openProduct(slug) {
  showProductDetail(slug, {
    pushHistory: true,
    onBack: async (cat) => {
      if (cat && state.category !== cat) {
        state.category = cat;
      }
      updateHeroAndHeading();
      await loadProducts(openProduct);
      renderNavigation(selectCategory);
    },
  });
}

function wireEvents() {
  document.getElementById("logoBtn").addEventListener("click", () => selectCategory("All"));

  document.getElementById("heroTrendingBtn").addEventListener("click", async () => {
    state.sort = "trending";
    document.getElementById("sortSelect").value = "trending";
    await loadProducts(openProduct);
    document.getElementById("shopSection").scrollIntoView({ behavior: "smooth" });
  });

  document.getElementById("accountBtn").addEventListener("click", () => {
    if (state.user) {
      openProfileModal("profile", { onOpenOrders: openOrderHistoryModal });
    } else {
      openAuthModal("login");
    }
  });

  document.getElementById("wishBtn").addEventListener("click", () => openWishlistModal(openProduct));
  document.getElementById("ordersBtn").addEventListener("click", openOrderHistoryModal);
  document.getElementById("bagBtn").addEventListener("click", () =>
    openCartDrawer(() => openCheckoutModal(refreshAfterOrder))
  );

  document.getElementById("closeDrawerBtn").addEventListener("click", closeDrawer);
  document.getElementById("drawerBackdrop").addEventListener("click", closeDrawer);
  document.getElementById("closeModalBtn").addEventListener("click", closeModal);

  const searchInput = document.getElementById("searchInput");
  const clearBtn = document.getElementById("clearSearchBtn");

  searchInput.addEventListener("input", () => {
    state.search = searchInput.value;
    clearBtn.hidden = !searchInput.value;
    clearTimeout(searchDebounce);
    searchDebounce = setTimeout(async () => {
      await loadProducts(openProduct);
      renderNavigation(selectCategory);
    }, 180);
  });

  clearBtn.addEventListener("click", async () => {
    searchInput.value = "";
    state.search = "";
    clearBtn.hidden = true;
    await loadProducts(openProduct);
    renderNavigation(selectCategory);
  });

  document.getElementById("sortSelect").addEventListener("change", (e) => {
    state.sort = e.target.value;
    loadProducts(openProduct);
  });

  document.getElementById("inStockCheckbox").addEventListener("change", (e) => {
    state.inStockOnly = e.target.checked;
    loadProducts(openProduct);
  });

  document.addEventListener("modave:reset-filters", () => {
    searchInput.value = "";
    clearBtn.hidden = true;
    state.search = "";
    state.sort = "featured";
    state.inStockOnly = false;
    document.getElementById("sortSelect").value = "featured";
    document.getElementById("inStockCheckbox").checked = false;
    selectCategory("All");
  });

  document.addEventListener("modave:open-checkout", () =>
    openCheckoutModal(refreshAfterOrder)
  );

  document.addEventListener("modave:state-updated", () => {
    loadProducts(openProduct);
  });

  window.addEventListener("popstate", () => {
    const match = window.location.pathname.match(/^\/product\/([^/]+)$/);
    if (match) {
      showProductDetail(decodeURIComponent(match[1]), { pushHistory: false });
    } else {
      hideProductDetail({ pushHistory: false });
    }
  });
}

async function refreshAfterOrder() {
  await loadProducts(openProduct);
  if (state.activeProduct) {
    await showProductDetail(state.activeProduct.slug, { pushHistory: false });
  }
}

async function bootstrap() {
  wireEvents();
  updateHeroAndHeading();
  await Promise.all([refreshAuth(), refreshCart(), refreshWishlist()]);
  await loadProducts(openProduct);
  renderNavigation(selectCategory);

  const match = window.location.pathname.match(/^\/product\/([^/]+)$/);
  if (match) {
    await showProductDetail(decodeURIComponent(match[1]), { pushHistory: false });
  }
}

bootstrap();
