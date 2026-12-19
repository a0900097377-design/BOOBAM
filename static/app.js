(() => {
  const header = document.getElementById("siteHeader");
  const updateHeader = () => {
    header.classList.toggle("scrolled", window.scrollY > 36);
  };
  updateHeader();
  window.addEventListener("scroll", updateHeader, { passive: true });

  // 預設訂位日期設為明天
  const dateInput = document.getElementById("bookingDate");
  if (dateInput) {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    const iso = tomorrow.toISOString().split("T")[0];
    dateInput.min = new Date().toISOString().split("T")[0];
    dateInput.value = iso;
  }

  // 菜單分類篩選
  const tabBtns = document.querySelectorAll(".tab-btn");
  const menuCards = document.querySelectorAll(".menu-card");
  tabBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const category = btn.dataset.category;
      tabBtns.forEach((b) => {
        const isActive = b === btn;
        b.classList.toggle("active", isActive);
        b.setAttribute("aria-selected", String(isActive));
      });
      menuCards.forEach((card) => {
        const show = category === "全部" || card.dataset.category === category;
        card.hidden = !show;
      });
    });
  });

  // 點餐試算清單
  const cart = new Map();
  const cartToggle = document.getElementById("cartToggle");
  const cartDrawer = document.getElementById("cartDrawer");
  const drawerBackdrop = document.getElementById("drawerBackdrop");
  const drawerClose = document.getElementById("drawerClose");
  const drawerReserveBtn = document.getElementById("drawerReserveBtn");
  const cartCount = document.getElementById("cartCount");
  const cartItems = document.getElementById("cartItems");
  const cartSubtotal = document.getElementById("cartSubtotal");
  const cartService = document.getElementById("cartService");
  const cartTotal = document.getElementById("cartTotal");

  const openDrawer = () => {
    cartDrawer.hidden = false;
    drawerBackdrop.hidden = false;
  };
  const closeDrawer = () => {
    cartDrawer.hidden = true;
    drawerBackdrop.hidden = true;
  };

  cartToggle.addEventListener("click", openDrawer);
  drawerClose.addEventListener("click", closeDrawer);
  drawerBackdrop.addEventListener("click", closeDrawer);
  drawerReserveBtn.addEventListener("click", () => {
    closeDrawer();
    document.getElementById("reservation")?.scrollIntoView({ behavior: "smooth" });
  });

  const fmt = (n) => `NT$ ${n.toLocaleString("zh-TW")}`;

  const renderCart = () => {
    let count = 0;
    let subtotal = 0;
    cart.forEach((item) => {
      count += item.qty;
      subtotal += item.price * item.qty;
    });

    cartCount.textContent = String(count);
    const service = Math.round(subtotal * 0.1);
    cartSubtotal.textContent = fmt(subtotal);
    cartService.textContent = fmt(service);
    cartTotal.textContent = fmt(subtotal + service);

    if (cart.size === 0) {
      cartItems.innerHTML =
        '<p class="cart-empty">尚未加入任何品項，到「嚴選菜單」點擊 + 加入清單試試看。</p>';
      return;
    }

    cartItems.innerHTML = "";
    cart.forEach((item) => {
      const row = document.createElement("div");
      row.className = "cart-item";
      row.innerHTML = `
        <div>
          <strong>${item.name}</strong>
          <span>${fmt(item.price)} × ${item.qty}</span>
        </div>
        <div class="qty-controls">
          <button class="qty-btn" type="button" data-action="dec" data-id="${item.id}">−</button>
          <span>${item.qty}</span>
          <button class="qty-btn" type="button" data-action="inc" data-id="${item.id}">+</button>
        </div>
      `;
      cartItems.appendChild(row);
    });
  };

  document.querySelectorAll(".add-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.id;
      const name = btn.dataset.name;
      const price = Number(btn.dataset.price);
      const existing = cart.get(id);
      if (existing) {
        existing.qty += 1;
      } else {
        cart.set(id, { id, name, price, qty: 1 });
      }
      renderCart();

      const original = btn.textContent;
      btn.textContent = "已加入 ✓";
      setTimeout(() => {
        btn.textContent = original;
      }, 900);
    });
  });

  cartItems.addEventListener("click", (e) => {
    const target = e.target.closest(".qty-btn");
    if (!target) return;
    const id = target.dataset.id;
    const action = target.dataset.action;
    const item = cart.get(id);
    if (!item) return;

    if (action === "inc") {
      item.qty += 1;
    } else if (action === "dec") {
      item.qty -= 1;
      if (item.qty <= 0) cart.delete(id);
    }
    renderCart();
  });

  // 線上訂位表單送出 -> Flask POST /api/reservations
  const form = document.getElementById("reservationForm");
  const formError = document.getElementById("formError");
  const submitBtn = document.getElementById("submitBookingBtn");
  const bookingSuccess = document.getElementById("bookingSuccess");
  const resCode = document.getElementById("resCode");
  const resSummary = document.getElementById("resSummary");
  const resMessage = document.getElementById("resMessage");
  const resetBookingBtn = document.getElementById("resetBookingBtn");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    formError.hidden = true;
    submitBtn.disabled = true;
    const origText = submitBtn.textContent;
    submitBtn.textContent = "送出中…";

    const data = Object.fromEntries(new FormData(form).entries());

    try {
      const resp = await fetch("/api/reservations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      const result = await resp.json();

      if (!resp.ok || !result.ok) {
        formError.textContent = result.error || "送出失敗，請確認欄位是否正確。";
        formError.hidden = false;
        return;
      }

      const r = result.reservation;
      resCode.textContent = result.booking_code;
      resMessage.textContent = result.message;
      resSummary.innerHTML = `
        <dt>門市</dt><dd>${r.branch}（${r.branch_phone}）</dd>
        <dt>時間</dt><dd>${r.date} ${r.time}</dd>
        <dt>人數</dt><dd>${r.guests} 位（${r.seating}）</dd>
        <dt>姓名</dt><dd>${r.name}｜${r.phone}</dd>
      `;
      form.hidden = true;
      bookingSuccess.hidden = false;
    } catch (_err) {
      formError.textContent = "網路連線異常，請稍後再試。";
      formError.hidden = false;
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = origText;
    }
  });

  resetBookingBtn.addEventListener("click", () => {
    bookingSuccess.hidden = true;
    form.hidden = false;
  });
})();
