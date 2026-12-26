/* ═══════════════════════════════════════════════════════════════
   SENTINEL GRAND HOTEL — Platform Engine v5.0
   Dual Theme System (Dark / Light) + Professional Workspace Suite
   ═══════════════════════════════════════════════════════════════ */

(() => {
  "use strict";

  const KEY_THEME = "sentinel-theme";
  const page = document.body.dataset.page || "";

  /* ────────────────────────────────────────────
     1. THEME ENGINE (Dark & Light Mode)
     ──────────────────────────────────────────── */
  function getSavedTheme() {
    const saved = localStorage.getItem(KEY_THEME);
    if (saved === "light" || saved === "dark") return saved;
    return window.matchMedia &&
      window.matchMedia("(prefers-color-scheme: light)").matches
      ? "light"
      : "dark";
  }

  function applyTheme(theme, showNotification = false) {
    document.documentElement.setAttribute("data-theme", theme);
    document.body.setAttribute("data-theme", theme);

    document.querySelectorAll(".theme-toggle").forEach((btn) => {
      const icon = btn.querySelector(".theme-toggle-icon");
      const text = btn.querySelector(".theme-toggle-text");
      if (icon) icon.textContent = theme === "light" ? "☀️" : "🌙";
      if (text)
        text.textContent = theme === "light" ? "الوضع النهاري" : "الوضع الليلي";
      btn.setAttribute("aria-pressed", theme === "light" ? "true" : "false");
      btn.title =
        theme === "light"
          ? "التبديل إلى الوضع الليلي"
          : "التبديل إلى الوضع النهاري";
    });

    if (showNotification && window.toast) {
      window.toast(
        theme === "light"
          ? "تم التبديل إلى الوضع النهاري ☀️"
          : "تم التبديل إلى الوضع الليلي 🌙",
        "info",
      );
    }
  }

  const initialTheme = getSavedTheme();
  applyTheme(initialTheme, false);

  function toggleTheme() {
    const current =
      document.documentElement.getAttribute("data-theme") || "dark";
    const next = current === "light" ? "dark" : "light";
    localStorage.setItem(KEY_THEME, next);
    applyTheme(next, true);
  }

  function setupThemeToggle() {
    const existing = document.querySelectorAll(".theme-toggle");
    if (existing.length > 0) {
      existing.forEach((b) => {
        b.removeEventListener("click", toggleTheme);
        b.addEventListener("click", toggleTheme);
      });
      return;
    }

    const topbar = document.querySelector(".topbar");
    if (!topbar) return;

    const toggleBtn = document.createElement("button");
    toggleBtn.type = "button";
    toggleBtn.className = "theme-toggle";
    toggleBtn.id = "themeToggle";
    toggleBtn.setAttribute(
      "aria-label",
      "تبديل المظهر بين الوضع الليلي والنهاري",
    );
    toggleBtn.innerHTML = `
      <span class="theme-toggle-icon">${initialTheme === "light" ? "☀️" : "🌙"}</span>
      <span class="theme-toggle-text">${initialTheme === "light" ? "الوضع النهاري" : "الوضع الليلي"}</span>
      <span class="theme-toggle-track"><span class="theme-toggle-thumb"></span></span>
    `;
    toggleBtn.addEventListener("click", toggleTheme);

    const actionsArea = topbar.querySelector(".topbar-actions");
    const modalBtn = topbar.querySelector("[data-open-modal]");

    if (actionsArea) {
      actionsArea.prepend(toggleBtn);
    } else if (modalBtn) {
      modalBtn.parentNode.insertBefore(toggleBtn, modalBtn);
    } else {
      topbar.appendChild(toggleBtn);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setupThemeToggle);
  } else {
    setupThemeToggle();
  }

  if (window.matchMedia) {
    window
      .matchMedia("(prefers-color-scheme: light)")
      .addEventListener("change", (e) => {
        if (!localStorage.getItem(KEY_THEME)) {
          applyTheme(e.matches ? "light" : "dark", false);
        }
      });
  }

  /* ────────────────────────────────────────────
     2. NAVIGATION & WORKSPACE
     ──────────────────────────────────────────── */
  document.querySelectorAll("[data-nav]").forEach((a) => {
    a.classList.toggle("active", a.dataset.nav === page);
  });

  document.getElementById("toggle")?.addEventListener("click", () => {
    document.querySelector(".sidebar")?.classList.toggle("open");
  });

  document.addEventListener("click", (e) => {
    const sidebar = document.querySelector(".sidebar");
    const toggle = document.getElementById("toggle");
    if (
      sidebar &&
      sidebar.classList.contains("open") &&
      !sidebar.contains(e.target) &&
      e.target !== toggle &&
      !toggle?.contains(e.target)
    ) {
      sidebar.classList.remove("open");
    }
  });

  /* ────────────────────────────────────────────
     3. TABLE SEARCH & FILTERING
     ──────────────────────────────────────────── */
  const search = document.getElementById("tableSearch");
  search?.addEventListener("input", () => {
    const q = search.value.trim().toLowerCase();
    document.querySelectorAll("tbody tr").forEach((r) => {
      r.style.display = r.textContent.toLowerCase().includes(q) ? "" : "none";
    });
  });

  document.getElementById("statusFilter")?.addEventListener("change", (e) => {
    const v = e.target.value;
    document.querySelectorAll("tbody tr").forEach((r) => {
      r.style.display = !v || r.textContent.includes(v) ? "" : "none";
    });
  });

  /* ────────────────────────────────────────────
     4. MODAL SYSTEM
     ──────────────────────────────────────────── */
  const modal = document.getElementById("modal");
  document
    .querySelectorAll("[data-open-modal]")
    .forEach((b) =>
      b.addEventListener("click", () => modal?.classList.add("show")),
    );
  document
    .querySelectorAll("[data-close-modal]")
    .forEach((b) =>
      b.addEventListener("click", () => modal?.classList.remove("show")),
    );
  modal?.addEventListener("click", (e) => {
    if (e.target === modal) modal.classList.remove("show");
  });

  /* ────────────────────────────────────────────
     5. TOAST NOTIFICATIONS
     ──────────────────────────────────────────── */
  function toast(t, type = "info") {
    let el = document.getElementById("toast");
    if (!el) {
      el = document.createElement("div");
      el.id = "toast";
      el.className = "toast";
      document.body.appendChild(el);
    }
    el.textContent = t;
    el.className = "toast show";
    el.style.borderColor =
      type === "success"
        ? "var(--success)"
        : type === "error"
          ? "var(--danger)"
          : "var(--gold)";
    clearTimeout(el._timer);
    el._timer = setTimeout(() => el.classList.remove("show"), 3400);
  }
  window.toast = toast;

  /* ────────────────────────────────────────────
     6. RECORD FORM HANDLER
     Ready for API integration: replace fetch() body with real endpoint
     ──────────────────────────────────────────── */
  document.getElementById("recordForm")?.addEventListener("submit", (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const payload = Object.fromEntries(formData.entries());

    /* TODO: POST /api/records
    fetch('/api/records', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    .then(res => res.json())
    .then(data => {
      modal?.classList.remove('show');
      toast('تم حفظ السجل بنجاح', 'success');
    })
    .catch(() => toast('تعذّر الاتصال بالخادم، يُرجى المحاولة لاحقاً', 'error'));
    */

    // UI placeholder until API is connected
    modal?.classList.remove("show");
    toast("تم إرسال البيانات — في انتظار ربط الـ API", "info");
  });

  /* ────────────────────────────────────────────
     7. ACTION BUTTONS
     Buttons with [data-action] fire API-ready handlers
     ──────────────────────────────────────────── */
  document.querySelectorAll("[data-action]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const action = btn.dataset.action;
      const value = btn.dataset.value || "";
      /* TODO: dispatch to real API handler based on action name */
      toast(`الإجراء "${action}" — جاهز للربط مع API`, "info");
    });
  });

  /* ────────────────────────────────────────────
     8. CSV EXPORT
     ──────────────────────────────────────────── */
  document.getElementById("exportCSV")?.addEventListener("click", () => {
    const table = document.querySelector("table");
    if (!table) return;
    const csv =
      "\ufeff" +
      [...table.rows]
        .map((r) =>
          [...r.cells]
            .map((c) => '"' + c.innerText.replace(/"/g, '""') + '"')
            .join(","),
        )
        .join("\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([csv], { type: "text/csv;charset=utf-8" }),
    );
    a.download = (page || "sentinel-export") + ".csv";
    a.click();
    URL.revokeObjectURL(a.href);
    toast("تم تصدير البيانات إلى ملف CSV بنجاح", "success");
  });

  /* ────────────────────────────────────────────
     9. ANIMATED KPI COUNTERS
     ──────────────────────────────────────────── */
  function animateCounters() {
    document.querySelectorAll(".stat b").forEach((el) => {
      const raw = el.textContent.trim();
      const hasPercent = raw.includes("%");
      const hasComma = raw.includes(",");
      const num = parseFloat(raw.replace(/[^0-9.]/g, ""));
      if (!num || isNaN(num)) return;
      const duration = 1200;
      const startTime = performance.now();
      const step = (timestamp) => {
        const progress = Math.min((timestamp - startTime) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = Math.floor(eased * num);
        if (hasPercent) {
          el.textContent = (eased * num).toFixed(1) + "%";
        } else if (hasComma) {
          el.textContent = current.toLocaleString("en-US");
        } else {
          el.textContent = String(current).padStart(2, "0");
        }
        if (progress < 1) requestAnimationFrame(step);
        else el.textContent = raw;
      };
      requestAnimationFrame(step);
    });
  }

  const statsGrid = document.querySelector(".stats");
  if (statsGrid && "IntersectionObserver" in window) {
    const obs = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            animateCounters();
            obs.unobserve(e.target);
          }
        });
      },
      { threshold: 0.25 },
    );
    obs.observe(statsGrid);
  } else {
    animateCounters();
  }

  /* ────────────────────────────────────────────
     10. TOPBAR SCROLL SENSING
     ──────────────────────────────────────────── */
  const topbar = document.querySelector(".topbar");
  if (topbar) {
    window.addEventListener(
      "scroll",
      () => {
        topbar.style.borderBottomColor =
          window.scrollY > 20 ? "var(--gold)" : "var(--topbar-border)";
      },
      { passive: true },
    );
  }

  /* ────────────────────────────────────────────
     11. GLOBAL API — Exposed for external triggers
     ──────────────────────────────────────────── */
  window.sentinelTheme = {
    get: () => document.documentElement.getAttribute("data-theme") || "dark",
    set: applyTheme,
    toggle: toggleTheme,
  };

  /* ────────────────────────────────────────────
     12. LANDING PAGE (index.html) EXTRAS
     Navbar scroll effect + theme toggle pill sync
     ──────────────────────────────────────────── */
  if (document.querySelector(".pub-nav")) {
    const pillBtn = document.getElementById("homeThemeToggle");
    const pillIcon = document.getElementById("homeThemeIcon");
    const pillText = document.getElementById("homeThemeText");

    function syncPill(theme) {
      if (pillIcon)
        pillIcon.textContent =
          theme === "light" ? "\u2600\uFE0F" : "\uD83C\uDF19";
      if (pillText)
        pillText.textContent =
          theme === "light"
            ? "\u0627\u0644\u0648\u0636\u0639 \u0627\u0644\u0646\u0647\u0627\u0631\u064A"
            : "\u0627\u0644\u0648\u0636\u0639 \u0627\u0644\u0644\u064A\u0644\u064A";
    }

    syncPill(initialTheme);

    pillBtn?.addEventListener("click", () => {
      toggleTheme();
      syncPill(document.documentElement.getAttribute("data-theme") || "dark");
    });

    const pubNavEl = document.querySelector(".pub-nav");
    window.addEventListener(
      "scroll",
      () => {
        const isLight =
          document.documentElement.getAttribute("data-theme") === "light";
        if (window.scrollY > 50) {
          pubNavEl.style.background = isLight
            ? "rgba(255,255,255,0.98)"
            : "rgba(7,16,28,0.98)";
          pubNavEl.style.boxShadow = "0 4px 20px rgba(0,0,0,0.12)";
        } else {
          pubNavEl.style.background = "";
          pubNavEl.style.boxShadow = "";
        }
      },
      { passive: true },
    );
  }
})();
