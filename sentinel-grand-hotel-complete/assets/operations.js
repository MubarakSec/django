/* ═══════════════════════════════════════════════════════════════
   SENTINEL GRAND HOTEL — Operations Module v5.0
   Professional Frontend Shell — API-Ready Architecture
   Each function renders the page UI and prepares fetch() hooks.
   Connect each TODO block to your backend endpoints.
   ═══════════════════════════════════════════════════════════════ */

(() => {
  "use strict";

  const page = document.body.dataset.op;
  if (!page) return;

  /* ── Utility helpers ──────────────────────────────────────── */
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => [...document.querySelectorAll(s)];
  const safe = (t) =>
    String(t ?? "").replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  const el = (tag, cl, txt) => {
    const n = document.createElement(tag);
    if (cl) n.className = cl;
    if (txt !== undefined) n.textContent = txt;
    return n;
  };
  const money = (n) =>
    Number(n || 0).toLocaleString("en-US", {
      maximumFractionDigits: 2,
      minimumFractionDigits: 2,
    }) + " ريال";

  function show(msg, type = "info", target = "#opStatus") {
    const node = $(target) || $("#opStatus");
    if (node) {
      node.textContent = msg;
      node.className = "inline-status " + type;
      node.setAttribute("role", "status");
    } else if (window.toast) {
      window.toast(msg, type);
    }
  }

  function emptyState(
    tableSelector,
    colspan = 6,
    message = "لا توجد سجلات — ستظهر البيانات بعد الربط مع API",
  ) {
    const tbody = $(tableSelector);
    if (tbody)
      tbody.innerHTML = `<tr><td colspan="${colspan}" class="empty-state">${message}</td></tr>`;
  }

  function pill(status) {
    const map = {
      confirmed: { label: "حجز مؤكد", cls: "good" },
      checkedin: { label: "نزيل مقيم", cls: "good" },
      checkedout: { label: "غادر الفندق", cls: "bad" },
      active: { label: "نشط", cls: "good" },
      نشطة: { label: "نشطة", cls: "good" },
      ملغاة: { label: "ملغاة", cls: "bad" },
      منتهية: { label: "منتهية", cls: "bad" },
      مجدولة: { label: "مجدولة", cls: "warn" },
      مؤكد: { label: "مؤكد", cls: "good" },
      مرفوض: { label: "مرفوض", cls: "bad" },
    };
    const s = map[status] || { label: safe(status), cls: "warn" };
    return `<span class="pill ${s.cls}">${s.label}</span>`;
  }

  function actionButton(text, action, arg, cl = "light") {
    return `<button class="btn sm ${cl}" type="button" data-action="${safe(action)}" data-value="${safe(arg)}">${safe(text)}</button>`;
  }

  /* ── Loading / Error state ────────────────────────────────── */
  function renderLoading(container) {
    if (container)
      container.innerHTML =
        '<tr><td colspan="9" class="empty-state">جاري التحميل…</td></tr>';
  }

  function renderError(
    container,
    msg = "تعذّر تحميل البيانات — يُرجى مراجعة الاتصال بالخادم",
  ) {
    if (container)
      container.innerHTML = `<tr><td colspan="9" class="empty-state bad">${msg}</td></tr>`;
  }

  /* ══════════════════════════════════════════════════════════
     PAGE RENDERERS
     Each function initialises the page UI and wires form
     handlers that are ready to call real API endpoints.
     ══════════════════════════════════════════════════════════ */

  /* ── Operations Hub overview ─────────────────────────────── */
  function renderOverview() {
    /* TODO: GET /api/dashboard/kpis
    fetch('/api/dashboard/kpis')
      .then(r => r.json())
      .then(data => {
        const kpiEl = $('#opsOverviewKPIs');
        if (!kpiEl) return;
        kpiEl.innerHTML = data.kpis.map(k =>
          `<div class="ops-kpi"><small>${k.label}</small><strong>${k.value}</strong></div>`
        ).join('');
      })
      .catch(() => show('تعذّر تحميل لوحة المؤشرات', 'error'));

    fetch('/api/audit/recent')
      .then(r => r.json())
      .then(data => {
        const listEl = $('#opsAuditList');
        if (!listEl) return;
        listEl.innerHTML = data.events.length
          ? data.events.map(e => `<li><b>${safe(e.action)}</b><small>${safe(e.at)}</small></li>`).join('')
          : '<li><b>لا توجد أحداث حديثة</b></li>';
      })
      .catch(() => {});
    */

    // UI placeholder until API is connected
    const kpiEl = $("#opsOverviewKPIs");
    if (kpiEl) {
      const labels = [
        "الحجوزات المؤكدة",
        "النزلاء المقيمون",
        "طلبات المطعم",
        "الخدمات المجدولة",
        "الحوادث المفتوحة",
        "المفاتيح النشطة",
      ];
      kpiEl.innerHTML = labels
        .map(
          (l) =>
            `<div class="ops-kpi"><small>${l}</small><strong>—</strong><span>في انتظار البيانات</span></div>`,
        )
        .join("");
    }
    const listEl = $("#opsAuditList");
    if (listEl)
      listEl.innerHTML =
        "<li><b>سجل الأحداث يتوفر بعد ربط الـ API</b><small>الوقت الفعلي</small></li>";
  }

  /* ── Booking Wizard ──────────────────────────────────────── */
  function renderBooking() {
    /* TODO: GET /api/rooms/available → populate room select
    fetch('/api/rooms/available')
      .then(r => r.json())
      .then(rooms => {
        const sel = $('#bookingRoom');
        if (sel) sel.innerHTML = rooms.map(r =>
          `<option value="${r.id}">${safe(r.label)} — ${money(r.rate)}/ليلة</option>`
        ).join('');
      });
    */

    // Set default dates
    const today = new Date().toISOString().slice(0, 10);
    const tomorrow = new Date(Date.now() + 86400000 * 2)
      .toISOString()
      .slice(0, 10);
    const arriveEl = $("#bookingArrive");
    const departEl = $("#bookingDepart");
    if (arriveEl) {
      arriveEl.value = today;
      arriveEl.min = today;
    }
    if (departEl) {
      departEl.value = tomorrow;
      departEl.min = today;
    }

    emptyState("#bookingRows", 6, "الحجوزات ستظهر هنا بعد ربط قاعدة البيانات");

    $("#bookingForm")?.addEventListener("submit", (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const payload = Object.fromEntries(fd.entries());

      /* TODO: POST /api/bookings
      fetch('/api/bookings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      .then(r => r.json())
      .then(booking => {
        show('تم إنشاء الحجز ' + booking.id + ' بنجاح', 'success');
        e.target.reset();
      })
      .catch(() => show('تعذّر إنشاء الحجز — يُرجى المحاولة مرة أخرى', 'error'));
      */

      show("النموذج جاهز — قم بتوصيل POST /api/bookings لتفعيل الحفظ", "info");
    });
  }

  /* ── Payment Portal ──────────────────────────────────────── */
  function renderPayments() {
    /* TODO: GET /api/bookings → populate booking select
    fetch('/api/bookings')
      .then(r => r.json())
      .then(data => {
        const sel = $('#payBooking');
        if (sel) sel.innerHTML = '<option value="">اختر الحجز</option>' +
          data.map(b => `<option value="${b.id}">${safe(b.id + ' — ' + b.guest)}</option>`).join('');
      });
    */

    emptyState(
      "#paymentRows",
      5,
      "سجلات المدفوعات ستظهر هنا بعد ربط قاعدة البيانات",
    );

    $("#payForm")?.addEventListener("submit", (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const payload = Object.fromEntries(fd.entries());

      /* TODO: POST /api/payments
      fetch('/api/payments', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      .then(r => r.json())
      .then(rec => show('تمت العملية ' + rec.id + ' بنجاح', 'success'))
      .catch(() => show('تعذّر تسجيل الدفعة', 'error'));
      */

      show("النموذج جاهز — قم بتوصيل POST /api/payments لتفعيل الدفع", "info");
    });

    $("#printInvoice")?.addEventListener("click", () => {
      /* TODO: GET /api/invoices/:bookingId → render invoice preview */
      show("معاينة الفاتورة ستتوفر بعد ربط GET /api/invoices/:id", "info");
    });
  }

  /* ── Front Desk Workflow ─────────────────────────────────── */
  function renderFrontdesk() {
    /* TODO: GET /api/bookings → populate select
    fetch('/api/bookings')
      .then(r => r.json())
      .then(data => { /* populate #deskBooking */ /*  });
     */

    const info = $("#deskDetails");
    if (info)
      info.innerHTML =
        '<div class="empty-state">اختر حجزاً لعرض مراحل رحلة النزيل</div>';

    $("#deskBooking")?.addEventListener("change", () => {
      /* TODO: GET /api/bookings/:id → render details */
      show("تفاصيل الحجز ستظهر بعد ربط GET /api/bookings/:id", "info");
    });

    $("#doCheckin")?.addEventListener("click", () => {
      const bookingId = $("#deskBooking")?.value;
      if (!bookingId) return show("اختر حجزاً أولاً", "error");
      /* TODO: PATCH /api/bookings/:id/checkin */
      show(
        "تسجيل الوصول جاهز — قم بتوصيل PATCH /api/bookings/:id/checkin",
        "info",
      );
    });

    $("#doCheckout")?.addEventListener("click", () => {
      const bookingId = $("#deskBooking")?.value;
      if (!bookingId) return show("اختر حجزاً أولاً", "error");
      /* TODO: PATCH /api/bookings/:id/checkout */
      show(
        "تسجيل المغادرة جاهز — قم بتوصيل PATCH /api/bookings/:id/checkout",
        "info",
      );
    });
  }

  /* ── POS Terminal ─────────────────────────────────────────── */
  function renderPos() {
    /* TODO: GET /api/menu → render catalog cards
    fetch('/api/menu')
      .then(r => r.json())
      .then(items => {
        const cat = $('#posCatalog');
        if (!cat) return;
        cat.innerHTML = items.map(x =>
          `<div class="item-card">
            <div><b>${safe(x.name)}</b><small>${money(x.price)}</small></div>
            ${actionButton('إضافة', 'pos-add', x.id, 'gold')}
          </div>`
        ).join('');
      });

    fetch('/api/bookings?status=checkedin')
      .then(r => r.json())
      .then(data => {
        const sel = $('#posBooking');
        if (sel) sel.innerHTML = '<option value="">اختر الإقامة</option>' +
          data.map(b => `<option value="${b.id}">${safe(b.id + ' — ' + b.guest)}</option>`).join('');
      });
    */

    const cart = $("#posCart");
    if (cart)
      cart.innerHTML =
        '<div class="empty-state">اختر أصنافاً من القائمة لإضافتها إلى الطلب</div>';
    const catalog = $("#posCatalog");
    if (catalog)
      catalog.innerHTML =
        '<div class="empty-state">قائمة الأصناف ستظهر بعد ربط GET /api/menu</div>';

    emptyState("#posRows", 4, "سجلات الطلبات ستظهر هنا بعد ربط قاعدة البيانات");

    $("#placeOrder")?.addEventListener("click", () => {
      /* TODO: POST /api/orders */
      show("إرسال الطلب جاهز — قم بتوصيل POST /api/orders", "info");
    });
  }

  /* ── Restaurant Inventory ─────────────────────────────────── */
  function renderInventory() {
    /* TODO: GET /api/inventory
    fetch('/api/inventory')
      .then(r => r.json())
      .then(items => {
        const tbody = $('#inventoryRows');
        if (tbody) tbody.innerHTML = items.map(x =>
          `<tr>
            <td>${safe(x.id)}</td>
            <td>${safe(x.name)}</td>
            <td>${money(x.price)}</td>
            <td>${x.stock}</td>
            <td>${pill(x.stock < 5 ? 'منخفض' : 'متوفر')}</td>
            <td>${actionButton('إضافة 10', 'restock', x.id, 'outline')}</td>
          </tr>`
        ).join('');
      });
    */

    emptyState(
      "#inventoryRows",
      6,
      "بيانات المخزون ستظهر هنا بعد ربط GET /api/inventory",
    );

    window.__sentinelInventory = {
      restock: (id) => {
        /* TODO: PATCH /api/inventory/:id/restock */
        show(
          "تحديث المخزون جاهز — قم بتوصيل PATCH /api/inventory/:id/restock",
          "info",
        );
      },
    };
  }

  /* ── Guest Services (Laundry / Jacuzzi / Transport / Entertainment) ── */
  function renderService() {
    const type = page.slice("service-".length);
    const titles = {
      laundry: "المغاسل",
      jacuzzi: "حجز الجاكوزي",
      transport: "النقل والرحلات",
      entertainment: "الخدمات الترفيهية",
    };
    const icons = {
      laundry: "🧺",
      jacuzzi: "♨️",
      transport: "🚗",
      entertainment: "🎯",
    };

    const titleEl = $("#serviceTitle");
    const iconEl = $("#serviceIcon");
    if (titleEl) titleEl.textContent = titles[type] || "خدمة النزيل";
    if (iconEl) iconEl.textContent = icons[type] || "🛎️";

    /* TODO: GET /api/services/:type/options → populate #serviceType select
    fetch('/api/services/' + type + '/options')
      .then(r => r.json())
      .then(opts => {
        const sel = $('#serviceType');
        if (sel) sel.innerHTML = opts.map((o, i) =>
          `<option value="${o.id}">${safe(o.name)} — ${money(o.price)}</option>`
        ).join('');
      });

    fetch('/api/bookings?status=checkedin')
      .then(r => r.json())
      .then(data => {
        const sel = $('#serviceBooking');
        if (sel) sel.innerHTML = '<option value="">اختر الإقامة</option>' +
          data.map(b => `<option value="${b.id}">${safe(b.id + ' — ' + b.guest)}</option>`).join('');
      });
    */

    emptyState(
      "#serviceRows",
      5,
      "سجلات الخدمات ستظهر هنا بعد ربط قاعدة البيانات",
    );

    // Set default datetime
    const when = $("#serviceWhen");
    if (when) {
      const d = new Date(Date.now() + 86400000);
      when.value = d.toISOString().slice(0, 16);
    }

    $("#serviceForm")?.addEventListener("submit", (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const payload = Object.fromEntries(fd.entries());

      /* TODO: POST /api/services
      fetch('/api/services', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...payload, type })
      })
      .then(r => r.json())
      .then(rec => show('تم جدولة ' + rec.id + ' بنجاح', 'success'))
      .catch(() => show('تعذّر جدولة الخدمة', 'error'));
      */

      show(
        "النموذج جاهز — قم بتوصيل POST /api/services لتفعيل الجدولة",
        "info",
      );
    });
  }

  /* ── Access Control & Roles ───────────────────────────────── */
  function renderAccess() {
    /* TODO: GET /api/staff/roles */
    $("#demoLoginForm")?.addEventListener("submit", (e) => {
      e.preventDefault();
      /* TODO: POST /api/auth/switch-role (admin only) */
      show("تغيير الدور جاهز — قم بتوصيل POST /api/auth/switch-role", "info");
    });

    // MFA simulation UI
    $("#otpGenerate")?.addEventListener("click", () => {
      /* TODO: POST /api/auth/otp/generate */
      show(
        "إنشاء رمز OTP جاهز — قم بتوصيل POST /api/auth/otp/generate",
        "info",
      );
    });

    $("#demoMfaForm")?.addEventListener("submit", (e) => {
      e.preventDefault();
      /* TODO: POST /api/auth/otp/verify */
      show("التحقق من OTP جاهز — قم بتوصيل POST /api/auth/otp/verify", "info");
    });

    $("#roleCheck")?.addEventListener("click", () => {
      /* TODO: POST /api/auth/check-permission */
      show(
        "التحقق من الصلاحية جاهز — قم بتوصيل POST /api/auth/check-permission",
        "info",
      );
    });
  }

  /* ── Lock Credentials ─────────────────────────────────────── */
  function renderLocks() {
    /* TODO: GET /api/keys → populate table
    fetch('/api/keys')
      .then(r => r.json())
      .then(keys => { /* render #keyRows */ /* });
     */

    emptyState(
      "#keyRows",
      6,
      "سجلات المفاتيح ستظهر هنا بعد ربط قاعدة البيانات",
    );

    $("#issueKey")?.addEventListener("click", () => {
      const bookingId = $("#keyBooking")?.value;
      if (!bookingId) return show("اختر الحجز أولاً", "error");
      /* TODO: POST /api/keys */
      show("إصدار المفتاح جاهز — قم بتوصيل POST /api/keys", "info");
    });

    window.__sentinelKeys = {
      revoke: (id) => {
        /* TODO: DELETE /api/keys/:id */
        show("إلغاء المفتاح جاهز — قم بتوصيل DELETE /api/keys/:id", "info");
      },
    };
  }

  /* ── Guest Privacy ────────────────────────────────────────── */
  function renderPrivacy() {
    /* TODO: GET /api/privacy/requests */
    emptyState(
      "#privacyRows",
      4,
      "طلبات الخصوصية ستظهر هنا بعد ربط قاعدة البيانات",
    );

    $("#privacyBooking")?.addEventListener("change", () => {
      /* TODO: GET /api/bookings/:id → show anonymized preview */
      show("معاينة الإخفاء ستتوفر بعد ربط GET /api/bookings/:id", "info");
    });

    $("#privacyRequest")?.addEventListener("click", () => {
      /* TODO: POST /api/privacy/requests */
      show("طلب الخصوصية جاهز — قم بتوصيل POST /api/privacy/requests", "info");
    });
  }

  /* ── Session Control ──────────────────────────────────────── */
  function renderSessions() {
    /* TODO: GET /api/sessions
    fetch('/api/sessions')
      .then(r => r.json())
      .then(sessions => { /* render #sessionRows */ /* });
     */

    emptyState(
      "#sessionRows",
      6,
      "الجلسات النشطة ستظهر هنا بعد ربط قاعدة البيانات",
    );

    $("#addSession")?.addEventListener("click", () => {
      /* TODO: POST /api/sessions (admin) */
      show("إنشاء الجلسة جاهز — قم بتوصيل POST /api/sessions", "info");
    });

    window.__sentinelSessions = {
      revoke: (id) => {
        /* TODO: DELETE /api/sessions/:id */
        show("إنهاء الجلسة جاهز — قم بتوصيل DELETE /api/sessions/:id", "info");
      },
    };
  }

  /* ── Incident Workflow ────────────────────────────────────── */
  function renderIncidents() {
    const steps = [
      "التحديد",
      "الاحتواء",
      "الاستئصال",
      "الاسترداد",
      "الدروس المستفادة",
    ];

    /* TODO: GET /api/incidents */
    emptyState(
      "#incidentRows",
      6,
      "سجلات الحوادث ستظهر هنا بعد ربط قاعدة البيانات",
    );

    $("#incidentForm")?.addEventListener("submit", (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const payload = Object.fromEntries(fd.entries());

      /* TODO: POST /api/incidents
      fetch('/api/incidents', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      .then(r => r.json())
      .then(rec => { show('فُتح سجل الحادث ' + rec.id, 'success'); e.target.reset(); })
      .catch(() => show('تعذّر فتح الحادث', 'error'));
      */

      show("النموذج جاهز — قم بتوصيل POST /api/incidents", "info");
    });

    window.__sentinelIncidents = {
      advance: (id) => {
        /* TODO: PATCH /api/incidents/:id/advance */
        show(
          "تقدم مرحلة الحادث جاهز — قم بتوصيل PATCH /api/incidents/:id/advance",
          "info",
        );
      },
    };
  }

  /* ── Reports Workspace ────────────────────────────────────── */
  function renderReports() {
    /* TODO: GET /api/reports/:kind?from=&to=
    function loadReport() {
      const kind = $('#reportKind')?.value || 'bookings';
      const from = $('#reportFrom')?.value || '';
      const to   = $('#reportTo')?.value || '';
      fetch(`/api/reports/${kind}?from=${from}&to=${to}`)
        .then(r => r.json())
        .then(data => { /* render #reportRows */ /* });
    }
    $('#reportKind')?.addEventListener('change', loadReport);
    $('#reportFrom')?.addEventListener('change', loadReport);
    $('#reportTo')?.addEventListener('change', loadReport);
    loadReport();
    */

    emptyState(
      "#reportRows",
      5,
      "نتائج التقرير ستظهر هنا بعد ربط GET /api/reports/:kind",
    );

    $("#downloadReport")?.addEventListener("click", () => {
      /* TODO: GET /api/reports/:kind/export?format=csv */
      show(
        "تصدير التقرير جاهز — قم بتوصيل GET /api/reports/:kind/export",
        "info",
      );
    });
  }

  /* ── Staff Accounts ───────────────────────────────────────── */
  function renderStaff() {
    /* TODO: GET /api/staff
    fetch('/api/staff')
      .then(r => r.json())
      .then(staff => { /* render #staffRows */ /* });
     */

    emptyState(
      "#staffRows",
      4,
      "قائمة الموظفين ستظهر هنا بعد ربط GET /api/staff",
    );

    $("#staffAddForm")?.addEventListener("submit", (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const payload = Object.fromEntries(fd.entries());

      /* TODO: POST /api/staff
      fetch('/api/staff', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      .then(r => r.json())
      .then(rec => { show('تمت إضافة ' + rec.name + ' بنجاح', 'success'); e.target.reset(); })
      .catch(() => show('تعذّر إضافة الموظف', 'error'));
      */

      show("النموذج جاهز — قم بتوصيل POST /api/staff", "info");
    });

    $("#staffRows")?.addEventListener("change", (e) => {
      const staffId = e.target.dataset.staffId;
      if (!staffId) return;
      /* TODO: PATCH /api/staff/:id/role */
      show("تحديث الدور جاهز — قم بتوصيل PATCH /api/staff/:id/role", "info");
    });
  }

  /* ── Security Scenarios ───────────────────────────────────── */
  function renderScenarios() {
    const scenarios = {
      idor: {
        title: "محاولة IDOR",
        describe: "نزيل يحاول الوصول إلى بيانات حجز لا يملكه عبر تغيير المعرّف.",
        effect: "403 — يجب التحقق من ملكية السجل على الخادم.",
      },
      price: {
        title: "التلاعب بالسعر",
        describe: "تغيير المبلغ في طلب HTTP بدلاً من الاعتماد على أسعار الخادم.",
        effect: "رفض المبلغ المعدَّل وإعادة حسابه على الخادم.",
      },
      checkout: {
        title: "تجاوز شرط الدفع",
        describe: "طلب المغادرة مع وجود مستحقات مالية غير مسددة.",
        effect: "409 — رفض المغادرة حتى تسوية المستحقات.",
      },
      role: {
        title: "رفع الصلاحيات",
        describe: "موظف استقبال يحاول الوصول إلى تقرير مالي مقيّد.",
        effect: "403 — رفض بموجب سياسة صلاحيات الخادم.",
      },
      lock: {
        title: "مفتاح منتهي الصلاحية",
        describe: "محاولة فتح غرفة بمفتاح ملغى أو منتهي بعد تسجيل الخروج.",
        effect: "رفض المفتاح الملغى أو منتهي الصلاحية.",
      },
      xss: {
        title: "مدخل نصي غير آمن",
        describe: "إدخال شيفرة ضمن حقل نصي ومحاولة عرضها كـ HTML.",
        effect: "ترميز المخرجات والتحقق من المدخلات وفق السياق.",
      },
    };

    const sel = $("#scenarioType");
    if (sel) {
      sel.innerHTML = Object.entries(scenarios)
        .map(([k, v]) => `<option value="${k}">${safe(v.title)}</option>`)
        .join("");
    }

    function summary() {
      const x = scenarios[$("#scenarioType")?.value];
      if (!x) return;
      const explainEl = $("#scenarioExplain");
      const expectedEl = $("#scenarioExpected");
      if (explainEl) explainEl.textContent = x.describe;
      if (expectedEl) expectedEl.textContent = x.effect;
    }

    sel?.addEventListener("change", summary);

    $("#runScenario")?.addEventListener("click", () => {
      const x = scenarios[$("#scenarioType")?.value];
      if (!x) return;
      const logEl = $("#scenarioLog");
      if (logEl)
        logEl.innerHTML = `<div class="alert-card bad">النتيجة المتوقعة: ${safe(x.effect)}</div>`;
      show("السيناريو: " + x.effect, "error");
    });

    summary();
  }

  /* ── Delegated action dispatcher ─────────────────────────── */
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-action]");
    if (!btn) return;
    const action = btn.dataset.action;
    const value = btn.dataset.value;
    switch (action) {
      case "pos-add":
        window.__sentinelPos?.add(value);
        break;
      case "pos-remove":
        window.__sentinelPos?.remove(value);
        break;
      case "restock":
        window.__sentinelInventory?.restock(value);
        break;
      case "revoke-key":
        window.__sentinelKeys?.revoke(value);
        break;
      case "revoke-session":
        window.__sentinelSessions?.revoke(value);
        break;
      case "incident-next":
        window.__sentinelIncidents?.advance(value);
        break;
    }
  });

  /* ── Route to correct page renderer ──────────────────────── */
  ({
    "operations-hub": renderOverview,
    "booking-wizard": renderBooking,
    "payment-portal": renderPayments,
    "frontdesk-workflow": renderFrontdesk,
    "pos-terminal": renderPos,
    "restaurant-inventory": renderInventory,
    "service-laundry": renderService,
    "service-jacuzzi": renderService,
    "service-transport": renderService,
    "service-entertainment": renderService,
    "access-workflow": renderAccess,
    "lock-credentials": renderLocks,
    "guest-privacy": renderPrivacy,
    "session-control": renderSessions,
    "incident-workflow": renderIncidents,
    "reports-workspace": renderReports,
    "staff-accounts": renderStaff,
    "security-scenarios": renderScenarios,
  })[page]?.();
})();
