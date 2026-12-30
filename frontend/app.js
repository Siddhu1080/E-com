const API_BASE = window.NORTHSTAR_API_URL || "http://127.0.0.1:8001";

const state = {
  sessionId: localStorage.getItem("northstar_session") || crypto.randomUUID(),
  products: [],
  categories: [],
  categoryId: null,
  search: "",
};
localStorage.setItem("northstar_session", state.sessionId);

const productGrid = document.querySelector("#productGrid");
const categoryTabs = document.querySelector("#categoryTabs");
const cartDrawer = document.querySelector("#cartDrawer");
const cartItems = document.querySelector("#cartItems");
const overlay = document.querySelector("#overlay");
const checkoutModal = document.querySelector("#checkoutModal");

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) {
    let detail = "The request could not be completed";
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch {}
    throw new Error(detail);
  }
  return response.status === 204 ? null : response.json();
}

function money(value) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(value);
}

function showToast(message) {
  const toast = document.querySelector("#toast");
  toast.textContent = message;
  toast.classList.add("show");
  window.clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => toast.classList.remove("show"), 2400);
}

function renderCategories() {
  const allTab = `<button class="category-tab ${state.categoryId === null ? "active" : ""}" data-category="">All</button>`;
  const tabs = state.categories.map((category) =>
    `<button class="category-tab ${state.categoryId === category.id ? "active" : ""}" data-category="${category.id}">${escapeHtml(category.name)}</button>`
  ).join("");
  categoryTabs.innerHTML = allTab + tabs;
  categoryTabs.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => {
      state.categoryId = button.dataset.category ? Number(button.dataset.category) : null;
      loadProducts();
    });
  });
}

function productImage(product) {
  if (product.image_url) {
    return `<img src="${escapeAttribute(product.image_url)}" alt="${escapeAttribute(product.name)}" loading="lazy" onerror="this.replaceWith(this.ownerDocument.createElement('span'))" />`;
  }
  return '<span class="product-placeholder" aria-hidden="true"></span>';
}

function renderProducts() {
  if (!state.products.length) {
    productGrid.innerHTML = '<div class="empty-state">No products match your selection.</div>';
    return;
  }
  productGrid.innerHTML = state.products.map((product) => `
    <article class="product-card">
      <div class="product-image">
        ${productImage(product)}
        <button class="quick-add" type="button" data-product-id="${product.id}" aria-label="Add ${escapeAttribute(product.name)} to cart" ${product.stock < 1 ? "disabled" : ""}>+</button>
      </div>
      <div class="product-info">
        <div>
          <h3>${escapeHtml(product.name)}</h3>
          <p>${escapeHtml(product.description || "Northstar collection")}</p>
        </div>
        <span class="product-price">${money(product.price)}</span>
      </div>
    </article>
  `).join("");
  productGrid.querySelectorAll(".quick-add").forEach((button) => {
    button.addEventListener("click", () => addToCart(Number(button.dataset.productId)));
  });
}

function escapeHtml(value) {
  const element = document.createElement("div");
  element.textContent = String(value);
  return element.innerHTML;
}

function escapeAttribute(value) {
  return escapeHtml(value).replaceAll('"', "&quot;");
}

async function loadProducts() {
  const params = new URLSearchParams();
  if (state.search) params.set("search", state.search);
  if (state.categoryId !== null) params.set("category_id", state.categoryId);
  try {
    state.products = await api(`/products${params.size ? `?${params}` : ""}`);
    renderProducts();
  } catch (error) {
    productGrid.innerHTML = `<div class="empty-state">Could not load products. ${escapeHtml(error.message)}.</div>`;
  }
}

async function loadCategories() {
  try {
    state.categories = await api("/categories");
    renderCategories();
  } catch (error) {
    categoryTabs.innerHTML = "";
  }
}

async function addToCart(productId) {
  try {
    await api(`/cart/${encodeURIComponent(state.sessionId)}`, {
      method: "POST",
      body: JSON.stringify({ product_id: productId, quantity: 1 }),
    });
    showToast("Added to cart");
    await loadCart();
  } catch (error) {
    showToast(error.message);
  }
}

async function loadCart() {
  try {
    const items = await api(`/cart/${encodeURIComponent(state.sessionId)}`);
    const count = items.reduce((sum, item) => sum + item.quantity, 0);
    const subtotal = items.reduce((sum, item) => sum + Number(item.line_total), 0);
    document.querySelector("#cartCount").textContent = count;
    document.querySelector("#cartSubtotal").textContent = money(subtotal);
    document.querySelector("#checkoutButton").disabled = items.length === 0;

    if (!items.length) {
      cartItems.innerHTML = '<div class="empty-state">Your cart is empty.</div>';
      return;
    }
    cartItems.innerHTML = items.map((item) => `
      <article class="cart-item">
        <div class="cart-thumb">${item.image_url ? `<img src="${escapeAttribute(item.image_url)}" alt="${escapeAttribute(item.product_name)}" onerror="this.replaceWith(this.ownerDocument.createElement('span'))" />` : "<span></span>"}</div>
        <div>
          <h3>${escapeHtml(item.product_name)}</h3>
          <small>${money(item.unit_price)}</small>
          <div class="cart-controls">
            <button type="button" data-action="decrease" data-item-id="${item.id}" aria-label="Decrease quantity">−</button>
            <span>${item.quantity}</span>
            <button type="button" data-action="increase" data-item-id="${item.id}" aria-label="Increase quantity">+</button>
          </div>
        </div>
        <button class="icon-button" type="button" data-action="remove" data-item-id="${item.id}" aria-label="Remove item">×</button>
      </article>
    `).join("");
  } catch (error) {
    cartItems.innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
  }
}

async function changeCartItem(itemId, action) {
  const item = await api(`/cart/${encodeURIComponent(state.sessionId)}`);
  const selected = item.find((cartItem) => cartItem.id === itemId);
  if (!selected) return;
  if (action === "remove") {
    await api(`/cart/${encodeURIComponent(state.sessionId)}/${itemId}`, { method: "DELETE" });
  } else {
    const quantity = action === "increase" ? selected.quantity + 1 : selected.quantity - 1;
    if (quantity < 1) {
      await api(`/cart/${encodeURIComponent(state.sessionId)}/${itemId}`, { method: "DELETE" });
    } else {
      await api(`/cart/${encodeURIComponent(state.sessionId)}/${itemId}`, {
        method: "PUT",
        body: JSON.stringify({ quantity }),
      });
    }
  }
  await loadCart();
}

function openCart() {
  cartDrawer.classList.add("open");
  overlay.classList.add("open");
  cartDrawer.setAttribute("aria-hidden", "false");
}

function closeCart() {
  cartDrawer.classList.remove("open");
  overlay.classList.remove("open");
  cartDrawer.setAttribute("aria-hidden", "true");
}

document.querySelector("#cartButton").addEventListener("click", openCart);
document.querySelector("#closeCart").addEventListener("click", closeCart);
overlay.addEventListener("click", closeCart);
cartItems.addEventListener("click", (event) => {
  const button = event.target.closest("[data-action]");
  if (!button) return;
  changeCartItem(Number(button.dataset.itemId), button.dataset.action).catch((error) => showToast(error.message));
});

document.querySelector("#checkoutButton").addEventListener("click", () => {
  closeCart();
  checkoutModal.showModal();
});
document.querySelector("#closeCheckout").addEventListener("click", () => checkoutModal.close());

document.querySelector("#checkoutForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const submitButton = event.currentTarget.querySelector('button[type="submit"]');
  submitButton.disabled = true;
  submitButton.textContent = "Placing order...";
  const formData = new FormData(event.currentTarget);
  const payload = Object.fromEntries(formData.entries());
  payload.phone = payload.phone || null;
  payload.session_id = state.sessionId;

  try {
    const order = await api("/checkout", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    checkoutModal.close();
    event.currentTarget.reset();
    await loadCart();
    await loadProducts();
    showToast(`Order #${order.id} placed`);
  } catch (error) {
    showToast(error.message);
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Place order";
  }
});

let searchTimer;
document.querySelector("#searchInput").addEventListener("input", (event) => {
  window.clearTimeout(searchTimer);
  searchTimer = window.setTimeout(() => {
    state.search = event.target.value.trim();
    loadProducts();
  }, 250);
});

loadCategories();
loadProducts();
loadCart();
