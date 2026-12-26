/* ═══════════════════════════════════════════════════════════════
   SENTINEL GRAND HOTEL — Django backend bridge
   Replaces localStorage/placeholder seams with real API calls.
   ═══════════════════════════════════════════════════════════════ */
(() => {
  "use strict";

  const page = document.body.dataset.op;
  const API = "/hotel/api";
  const $ = (s) => document.querySelector(s);
  const safe = (t) =>
    String(t ?? "").replace(/[&<>"']/g, (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
    );
  const money = (n) =>
    Number(n || 0).toLocaleString("en-US", { maximumFractionDigits: 2, minimumFractionDigits: 2 }) +
    " ريال";
  const csrfToken = () => $('meta[name="csrf-token"]')?.content || "";
  const statusBadge = (s) => {
    const map = {
      confirmed: ["حجز مؤكد", "warn"],
      checkedin: ["نزيل مقيم", "good"],
      checkedout: ["غادر الفندق", "bad"],
      cancelled: ["ملغاة", "bad"],
    };
    const [label, cls] = map[s] || [safe(s), "warn"];
    return `<span class="pill ${cls}">${label}</span>`;
  };

  function show(msg, type = "info") {
    const node = $("#opStatus");
    if (node) {
      node.textContent = msg;
      node.className = "inline-status " + type;
      node.setAttribute("role", "status");
    } else if (window.toast) {
      window.toast(msg, type);
    }
  }

  async function api(path, options = {}) {
    const opts = {
      credentials: "same-origin",
      headers: { "X-CSRFToken": csrfToken(), ...(options.headers || {}) },
      ...options,
    };
    if (opts.body && !(opts.body instanceof FormData) && typeof opts.body !== "string") {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(opts.body);
    }
    const response = await fetch(API + path, opts);
    if (response.status === 401) {
      show("يجب تسجيل الدخول من إدارة الإجازات للمتابعة: /hotel/leave/login/", "error");
      throw new Error("Unauthorized");
    }
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.error || "تعذّر إتمام العملية");
    }
    return data;
  }

  function run(task, successMessage) {
    task()
      .then((result) => {
        if (successMessage) show(successMessage, "success");
        return result;
      })
      .catch((err) => show(err.message || "حدث خطأ غير متوقع", "error"));
  }

  function rebind(selector, event, handler) {
    const node = $(selector);
    if (!node) return;
    const clone = node.cloneNode(true);
    node.parentNode.replaceChild(clone, node);
    clone.addEventListener(event, handler);
  }

  function fillSelect(selector, placeholder, rows, label, value = "id") {
    const sel = $(selector);
    if (!sel) return;
    sel.innerHTML =
      `<option value="">${placeholder}</option>` +
      rows.map((r) => `<option value="${safe(r[value])}">${safe(r[label])}</option>`).join("");
  }

  /* ── Operations Hub ─────────────────────────────────────────── */
  if (page === "operations-hub") {
    run(async () => {
      const [kpis, audit] = await Promise.all([api("/dashboard/kpis"), api("/audit/recent")]);
      const kpiEl = $("#opsOverviewKPIs");
      if (kpiEl) {
        kpiEl.innerHTML = kpis.kpis
          .map((k) => `<div class="ops-kpi"><small>${safe(k.label)}</small><strong>${safe(k.value)}</strong></div>`)
          .join("");
      }
      const listEl = $("#opsAuditList");
      if (listEl) {
        listEl.innerHTML = audit.events.length
          ? audit.events.map((e) => `<li><b>${safe(e.action)}</b> <small>${safe(e.detail || "")} · ${safe(e.at)}</small></li>`).join("")
          : "<li><b>لا توجد أحداث بعد</b></li>";
      }
    });
    rebind("#resetDemo", "click", () =>
      show("البيانات تُدار الآن عبر قاعدة بيانات Django — لا يوجد إعادة ضبط محلية", "info"),
    );
  }

  /* ── Booking Wizard ─────────────────────────────────────────── */
  if (page === "booking-wizard") {
    const loadRooms = () => {
      const arrive = $("#bookingArrive")?.value || "";
      const depart = $("#bookingDepart")?.value || "";
      const qs = arrive && depart ? `?arrive=${arrive}&depart=${depart}` : "";
      run(async () => {
        const rooms = await api("/rooms/available" + qs);
        const sel = $("#bookingRoom");
        if (sel) {
          const current = sel.value;
          sel.innerHTML = rooms
            .map((r) => `<option value="${r.id}">${safe(r.label)} — ${money(r.rate)}/ليلة</option>`)
            .join("");
          if (rooms.some((r) => String(r.id) === current)) sel.value = current;
          updateEstimate();
        }
      });
    };
    const loadBookings = () =>
      run(async () => {
        const rows = await api("/bookings");
        const tbody = $("#bookingRows");
        if (tbody) {
          tbody.innerHTML = rows.length
            ? rows.map((b) => `<tr>
                <td>${safe(b.code)}</td><td>${safe(b.guest)}</td><td>${safe(b.room)}</td>
                <td>${safe(b.arrive)}</td><td>${statusBadge(b.status)}</td><td>${money(b.balance)}</td>
              </tr>`).join("")
            : '<tr><td colspan="6" class="empty-state">لا توجد حجوزات بعد</td></tr>';
        }
      });
    const updateEstimate = () => {
      const sel = $("#bookingRoom");
      const opt = sel?.selectedOptions[0];
      const rate = opt ? Number(opt.textContent.match(/—\s*([\d.,]+)/)?.[1]?.replace(/,/g, "") || 0) : 0;
      const a = $("#bookingArrive")?.value;
      const d = $("#bookingDepart")?.value;
      const nights = a && d ? Math.max((new Date(d) - new Date(a)) / 86400000, 0) : 0;
      const coupon = ($("#bookingCoupon")?.value || "").trim().toUpperCase();
      const total = rate * nights * (coupon === "WELCOME10" ? 0.9 : 1);
      if ($("#bookingRate")) $("#bookingRate").textContent = money(rate);
      if ($("#bookingNights")) $("#bookingNights").textContent = nights;
      if ($("#bookingTotal")) $("#bookingTotal").textContent = money(total);
    };

    loadRooms();
    loadBookings();
    ["#bookingRoom", "#bookingArrive", "#bookingDepart", "#bookingCoupon"].forEach((s) =>
      $(s)?.addEventListener("change", updateEstimate),
    );
    $("#bookingArrive")?.addEventListener("change", loadRooms);
    $("#bookingDepart")?.addEventListener("change", loadRooms);

    rebind("#bookingForm", "submit", (e) => {
      e.preventDefault();
      const payload = Object.fromEntries(new FormData(e.target).entries());
      run(async () => {
        const booking = await api("/bookings", { method: "POST", body: payload });
        e.target.reset();
        loadRooms();
        loadBookings();
        show("تم إنشاء الحجز " + booking.code + " بنجاح", "success");
      });
    });
  }

  /* ── Payment Portal ─────────────────────────────────────────── */
  if (page === "payment-portal") {
    const loadBookings = () =>
      run(async () => {
        const rows = await api("/bookings");
        fillSelect("#payBooking", "اختر الحجز", rows, (b) => b.code + " — " + b.guest);
        loadPayments();
      });
    const loadPayments = () =>
      run(async () => {
        const rows = await api("/payments");
        const tbody = $("#paymentRows");
        if (tbody) {
          tbody.innerHTML = rows.length
            ? rows.map((p) => `<tr><td>${safe(p.booking)}</td><td>${money(p.amount)}</td><td>${safe(p.method)}</td><td>${safe(p.at)}</td></tr>`).join("")
            : '<tr><td colspan="4" class="empty-state">لا توجد مدفوعات بعد</td></tr>';
        }
      });
    const loadSummary = () => {
      const code = $("#payBooking")?.value;
      if (!code) return;
      run(async () => {
        const data = await api("/bookings");
        const b = data.find((x) => x.code === code);
        if (b) {
          if ($("#payRemaining")) $("#payRemaining").textContent = money(b.balance);
          if ($("#paySummary")) $("#paySummary").textContent = `${b.guest} — الإجمالي ${money(b.grand_total)} · المدفوع ${money(b.paid_total)}`;
          if ($("#payAmount")) $("#payAmount").max = b.balance;
        }
      });
    };
    loadBookings();
    rebind("#payBooking", "change", loadSummary);
    rebind("#payForm", "submit", (e) => {
      e.preventDefault();
      run(async () => {
        await api("/payments", { method: "POST", body: Object.fromEntries(new FormData(e.target).entries()) });
        e.target.reset();
        loadBookings();
        loadSummary();
        show("تم تسجيل الدفعة بنجاح", "success");
      });
    });
    rebind("#printInvoice", "click", () => {
      const code = $("#payBooking")?.value;
      if (!code) return show("اختر حجزاً أولاً", "error");
      run(async () => {
        const data = await api("/invoices/" + encodeURIComponent(code));
        const b = data.booking;
        const box = $("#invoicePreview");
        if (box) {
          box.hidden = false;
          box.innerHTML = `<b>فاتورة ${safe(b.code)} — ${safe(b.guest)}</b><br>
            الغرفة: ${safe(b.room)} · الإقامة: ${safe(b.arrive)} إلى ${safe(b.depart)}<br>
            إجمالي الغرفة: ${money(b.room_total)} · الإضافات: ${money(b.extras_total)}<br>
            المدفوع: ${money(b.paid_total)} · <b>المتبقي: ${money(b.balance)}</b>`;
        }
      });
    });
  }

  /* ── Front Desk Workflow ────────────────────────────────────── */
  if (page === "frontdesk-workflow") {
    const loadBookings = () =>
      run(async () => {
        const rows = await api("/bookings");
        fillSelect("#deskBooking", "اختر الحجز", rows, (b) => b.code + " — " + b.guest);
        const details = $("#deskDetails");
        if (details) details.innerHTML = '<div class="empty-state">اختر حجزاً لعرض مراحل رحلة النزيل</div>';
      });
    const showDetails = () => {
      const code = $("#deskBooking")?.value;
      if (!code) return;
      run(async () => {
        const rows = await api("/bookings");
        const b = rows.find((x) => x.code === code);
        const el = $("#deskDetails");
        if (b && el) {
          el.innerHTML = `<b>${safe(b.guest)}</b> — ${safe(b.room)}<br>
            ${safe(b.arrive)} → ${safe(b.depart)} · ${statusBadge(b.status)}<br>
            الإجمالي: ${money(b.grand_total)} · المدفوع: ${money(b.paid_total)} · <b>المتبقي: ${money(b.balance)}</b>`;
        }
      });
    };
    loadBookings();
    rebind("#deskBooking", "change", showDetails);
    const action = (endpoint, okMsg) => {
      const id = $("#deskBooking")?.value;
      if (!id) return show("اختر حجزاً أولاً", "error");
      run(async () => {
        const row = (await api("/bookings")).find((b) => b.code === id);
        await api(`/bookings/${row.pk}/${endpoint}`, { method: "PATCH" });
        showDetails();
        show(okMsg, "success");
      });
    };
    rebind("#doCheckin", "click", () => action("checkin", "تم تسجيل وصول النزيل بنجاح"));
    rebind("#doCheckout", "click", () => action("checkout", "تم تسجيل مغادرة النزيل بنجاح"));
  }

  /* ── POS Terminal ───────────────────────────────────────────── */
  if (page === "pos-terminal") {
    const cart = new Map();
    const renderCart = () => {
      const el = $("#posCart");
      const totalEl = $("#posTotal");
      if (el) {
        el.innerHTML = cart.size
          ? [...cart.entries()]
              .map(([id, item]) => `<div class="summary-line"><span>${safe(item.name)} × ${item.qty}</span>
                <span>${money(item.price * item.qty)}
                <button class="btn sm light" type="button" data-action="pos-remove" data-value="${id}">−</button></span></div>`)
              .join("")
          : '<div class="empty-state">اختر أصنافاً من القائمة لإضافتها إلى الطلب</div>';
      }
      const total = [...cart.values()].reduce((s, x) => s + x.price * x.qty, 0);
      if (totalEl) totalEl.textContent = money(total);
      return total;
    };
    const loadMenu = () =>
      run(async () => {
        const items = await api("/menu");
        const cat = $("#posCatalog");
        if (cat) {
          cat.innerHTML = items.map((x) =>
            `<div class="item-card"><div><b>${safe(x.name)}</b><small>${money(x.price)}</small></div>
             <button class="btn sm gold" type="button" data-action="pos-add" data-value="${x.id}">إضافة</button></div>`,
          ).join("");
        }
        window.__sentinelMenu = items;
      });
    const loadBookings = () =>
      run(async () => {
        const rows = await api("/bookings?status=checkedin");
        fillSelect("#posBooking", "اختر الإقامة", rows, (b) => b.code + " — " + b.guest);
      });
    const loadOrders = () =>
      run(async () => {
        const rows = await api("/orders");
        const tbody = $("#posRows");
        if (tbody) {
          tbody.innerHTML = rows.length
            ? rows.map((o) => `<tr><td>#${o.id}</td><td>${safe(o.booking)}</td><td>${safe(o.items)}</td><td>${money(o.total)}</td></tr>`).join("")
            : '<tr><td colspan="4" class="empty-state">لا توجد طلبات بعد</td></tr>';
        }
      });
    loadMenu();
    loadBookings();
    loadOrders();
    window.__sentinelPos = {
      add: (id) => {
        const item = (window.__sentinelMenu || []).find((x) => String(x.id) === String(id));
        if (!item) return;
        const current = cart.get(id) || { ...item, qty: 0 };
        current.qty += 1;
        cart.set(id, current);
        renderCart();
      },
      remove: (id) => {
        const current = cart.get(id);
        if (!current) return;
        current.qty -= 1;
        if (current.qty <= 0) cart.delete(id);
        renderCart();
      },
    };
    rebind("#placeOrder", "click", () => {
      const booking = $("#posBooking")?.value;
      if (!booking) return show("اختر إقامة نشطة أولاً", "error");
      if (!cart.size) return show("أضف أصنافاً إلى السلة أولاً", "error");
      const items = [...cart.values()].map((x) => ({ id: x.id, qty: x.qty }));
      run(async () => {
        await api("/orders", { method: "POST", body: { booking, items } });
        cart.clear();
        renderCart();
        loadOrders();
        show("تم اعتماد الطلب على حساب الغرفة", "success");
      });
    });
    renderCart();
  }

  /* ── Restaurant Inventory ───────────────────────────────────── */
  if (page === "restaurant-inventory") {
    const load = () =>
      run(async () => {
        const rows = await api("/inventory");
        const tbody = $("#inventoryRows");
        if (tbody) {
          tbody.innerHTML = rows.map((x) =>
            `<tr><td>${x.id}</td><td>${safe(x.name)}</td><td>${money(x.price)}</td>
             <td>${x.stock} ${safe(x.unit || "")}</td>
             <td>${x.stock < x.min_level ? '<span class="pill bad">منخفض</span>' : '<span class="pill good">متوفر</span>'}</td>
             <td><button class="btn sm outline" type="button" data-action="restock" data-value="${x.id}">إضافة 10</button></td></tr>`,
          ).join("");
        }
        if ($("#inventoryLow")) $("#inventoryLow").textContent = rows.filter((x) => x.stock < x.min_level).length;
      });
    load();
    window.__sentinelInventory = {
      restock: (id) =>
        run(async () => {
          await api(`/inventory/${id}/restock`, { method: "PATCH" });
          load();
          show("تم تحديث المخزون", "success");
        }),
    };
  }

  /* ── Guest Services ─────────────────────────────────────────── */
  if (page && page.startsWith("service-")) {
    const kind = page.slice("service-".length);
    const loadOptions = () =>
      run(async () => {
        const opts = await api(`/services/${kind}/options`);
        const sel = $("#serviceType");
        if (sel) {
          sel.innerHTML = opts.map((o) => `<option value="${o.id}">${safe(o.name)} — ${money(o.price)}</option>`).join("");
        }
        window.__sentinelServiceOptions = opts;
        updatePrice();
      });
    const loadBookings = () =>
      run(async () => {
        const rows = await api("/bookings?status=checkedin");
        fillSelect("#serviceBooking", "اختر الإقامة", rows, (b) => b.code + " — " + b.guest);
      });
    const loadRows = () =>
      run(async () => {
        const rows = (await api("/services")).filter((s) => true);
        const tbody = $("#serviceRows");
        if (tbody) {
          const filtered = rows.filter((r) => r.option);
          tbody.innerHTML = filtered.length
            ? filtered.map((r) => `<tr><td>${safe(r.booking)}</td><td>${safe(r.option)}</td><td>${safe(r.when)}</td><td>${money(r.charge)}</td><td>${safe(r.status)}</td></tr>`).join("")
            : '<tr><td colspan="5" class="empty-state">لا توجد خدمات مجدولة بعد</td></tr>';
        }
      });
    const updatePrice = () => {
      const id = $("#serviceType")?.value;
      const opt = (window.__sentinelServiceOptions || []).find((o) => String(o.id) === String(id));
      if ($("#servicePrice")) $("#servicePrice").textContent = opt ? money(opt.price) : "—";
    };
    loadOptions();
    loadBookings();
    loadRows();
    rebind("#serviceType", "change", updatePrice);
    rebind("#serviceForm", "submit", (e) => {
      e.preventDefault();
      const payload = Object.fromEntries(new FormData(e.target).entries());
      run(async () => {
        await api("/services", { method: "POST", body: { ...payload, type: kind } });
        e.target.reset();
        loadOptions();
        loadRows();
        show("تم جدولة الخدمة على حساب الغرفة", "success");
      });
    });
  }

  /* ── Reports Workspace ──────────────────────────────────────── */
  if (page === "reports-workspace") {
    const loadReport = () => {
      const kind = $("#reportKind")?.value || "bookings";
      const from = $("#reportFrom")?.value || "";
      const to = $("#reportTo")?.value || "";
      run(async () => {
        const data = await api(`/reports/${kind}?from=${from}&to=${to}`);
        const keys = data.rows.length ? Object.keys(data.rows[0]) : [];
        const head = $("#reportHead");
        const tbody = $("#reportRows");
        if (head) head.innerHTML = keys.length ? "<tr>" + keys.map((k) => `<th>${safe(k)}</th>`).join("") + "</tr>" : "";
        if (tbody) {
          tbody.innerHTML = data.rows.length
            ? data.rows.map((r) => "<tr>" + keys.map((k) => `<td>${safe(r[k])}</td>`).join("") + "</tr>").join("")
            : '<tr><td colspan="5" class="empty-state">لا توجد بيانات لهذا التقرير</td></tr>';
        }
        if ($("#reportCount")) $("#reportCount").textContent = data.count;
      });
    };
    loadReport();
    ["#reportKind", "#reportFrom", "#reportTo"].forEach((s) => rebind(s, "change", loadReport));
    rebind("#downloadReport", "click", () => {
      const kind = $("#reportKind")?.value || "bookings";
      const from = $("#reportFrom")?.value || "";
      const to = $("#reportTo")?.value || "";
      window.location.href = `${API}/reports/${kind}/export?from=${from}&to=${to}`;
    });
  }

  /* ── Staff Accounts ─────────────────────────────────────────── */
  if (page === "staff-accounts") {
    run(async () => {
      const staff = await api("/staff");
      const tbody = $("#staffRows");
      if (tbody) {
        tbody.innerHTML = staff.map((s) =>
          `<tr><td>${safe(s.name)}</td><td>${safe(s.email || s.username)}</td>
           <td>${safe(s.role)}</td><td>${s.status === "Active" ? '<span class="pill good">نشط</span>' : '<span class="pill bad">غير نشط</span>'}</td></tr>`,
        ).join("");
      }
    });
    rebind("#staffAddForm", "submit", (e) => {
      e.preventDefault();
      window.location.href = "/hotel/leave/add_user/";
    });
  }
})();
