(function () {
  "use strict";

  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  function shellQuote(value) {
    const text = String(value);
    if (/^[A-Za-z0-9_@%+=:,./-]+$/.test(text)) return text;
    return "'" + text.replace(/'/g, "'\\''") + "'";
  }

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (err) {
      const area = document.createElement("textarea");
      area.value = text;
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      const ok = document.execCommand("copy");
      document.body.removeChild(area);
      return ok;
    }
  }

  // Copy buttons
  $$("[data-copy-text]").forEach((button) => {
    button.addEventListener("click", async () => {
      const ok = await copyText(button.getAttribute("data-copy-text"));
      const old = button.textContent;
      button.textContent = ok ? "已复制" : "复制失败";
      setTimeout(() => (button.textContent = old), 1200);
    });
  });

  $$("[data-copy-target]").forEach((button) => {
    button.addEventListener("click", async () => {
      const target = document.getElementById(button.getAttribute("data-copy-target"));
      if (!target) return;
      const code = target.querySelector("code");
      const ok = await copyText((code || target).textContent);
      const old = button.textContent;
      button.textContent = ok ? "已复制" : "复制失败";
      setTimeout(() => (button.textContent = old), 1200);
    });
  });

  // Install tabs
  const installButtons = $$("[data-install-tab]");
  if (installButtons.length) {
    installButtons.forEach((button) => {
      button.addEventListener("click", () => {
        const name = button.getAttribute("data-install-tab");
        installButtons.forEach((item) => item.classList.toggle("active", item === button));
        $$("[data-install-panel]").forEach((panel) => {
          panel.hidden = panel.getAttribute("data-install-panel") !== name;
        });
      });
    });
    installButtons[0].classList.add("active");
  }

  // Tool page report drawer
  const reportDrawer = document.getElementById("report-drawer");
  if (reportDrawer) {
    const frame = document.getElementById("report-drawer-frame");
    const openButton = $("[data-report-open]");
    const standalone = $("#report-card .text-link");
    const open = () => {
      if (!frame || !standalone) return;
      if (!frame.src) frame.src = standalone.href;
      reportDrawer.hidden = false;
      reportDrawer.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
    };
    const close = () => {
      reportDrawer.hidden = true;
      reportDrawer.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
    };
    if (openButton) openButton.addEventListener("click", open);
    $$("[data-report-close]", reportDrawer).forEach((el) =>
      el.addEventListener("click", close)
    );
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !reportDrawer.hidden) close();
    });
  }

  // Tool page TOC active state
  const tocLinks = $$(".toc-link[href^='#']");
  if (tocLinks.length) {
    const sections = tocLinks
      .map((link) => document.getElementById(link.getAttribute("href").slice(1)))
      .filter(Boolean);
    const updateToc = () => {
      const marker = window.scrollY + 120;
      let active = sections[0];
      sections.forEach((section) => {
        if (section.offsetTop <= marker) active = section;
      });
      tocLinks.forEach((link) => {
        link.classList.toggle(
          "active",
          active && link.getAttribute("href") === `#${active.id}`
        );
      });
    };
    window.addEventListener("scroll", updateToc, { passive: true });
    updateToc();
  }

  // Catalog filters
  const table = document.getElementById("catalog-table");
  if (table) {
    const search = document.getElementById("catalog-search");
    const omics = document.getElementById("filter-omics");
    const stage = document.getElementById("filter-stage");
    const type = document.getElementById("filter-type");
    const wrapper = document.getElementById("filter-wrapper");
    const practice = document.getElementById("filter-practice");
    const count = document.getElementById("catalog-count");
    const empty = document.getElementById("catalog-empty");
    const pageSize = document.getElementById("catalog-page-size");
    const pagination = document.getElementById("catalog-pagination");
    const pageInfo = document.getElementById("catalog-page-info");
    const prev = document.getElementById("catalog-prev");
    const next = document.getElementById("catalog-next");
    const rows = $$(".tool-row", table);
    let currentPage = 1;

    const params = new URLSearchParams(window.location.search);
    if (params.get("q")) search.value = params.get("q");
    if (params.get("omics")) omics.value = params.get("omics");
    if (params.get("stage")) stage.value = params.get("stage");
    if (params.get("type")) type.value = params.get("type");
    if (params.get("wrapper")) wrapper.value = params.get("wrapper");
    if (params.get("practice")) practice.value = params.get("practice");

    function apply() {
      const needle = (search.value || "").trim().toLowerCase();
      const omicsValue = omics.value;
      const stageValue = stage.value;
      const typeValue = type.value;
      const wrapperValue = wrapper.value;
      const practiceValue = practice.value;
      const matched = rows.filter((row) =>
        (!needle || row.dataset.search.includes(needle)) &&
        (!omicsValue || row.dataset.omics.split(" ").includes(omicsValue)) &&
        (!stageValue || row.dataset.stages.split(" ").includes(stageValue)) &&
        (!typeValue || row.dataset.type === typeValue) &&
        (!wrapperValue || row.dataset.wrapper === wrapperValue) &&
        (!practiceValue || row.dataset.practice === practiceValue)
      );
      const size = Number(pageSize.value) || 0;
      const totalPages = size ? Math.max(1, Math.ceil(matched.length / size)) : 1;
      currentPage = Math.min(currentPage, totalPages);
      const start = size ? (currentPage - 1) * size : 0;
      const end = size ? start + size : matched.length;
      const visibleIds = new Set(matched.slice(start, end));
      rows.forEach((row) => { row.hidden = !visibleIds.has(row); });
      count.textContent = `显示 ${matched.length} / ${rows.length} 个工具`;
      empty.hidden = matched.length !== 0;
      pagination.hidden = matched.length === 0 || totalPages <= 1;
      pageInfo.textContent = size
        ? `第 ${currentPage} / ${totalPages} 页 · ${start + 1}-${Math.min(end, matched.length)} 条`
        : `全部 ${matched.length} 条`;
      prev.disabled = currentPage <= 1;
      next.disabled = currentPage >= totalPages;
    }

    [search, omics, stage, type, wrapper, practice].forEach((element) => {
      element.addEventListener("input", () => { currentPage = 1; apply(); });
      element.addEventListener("change", () => { currentPage = 1; apply(); });
    });
    pageSize.addEventListener("change", () => { currentPage = 1; apply(); });
    prev.addEventListener("click", () => { if (currentPage > 1) { currentPage -= 1; apply(); } });
    next.addEventListener("click", () => { currentPage += 1; apply(); });
    const reset = document.getElementById("reset-filters");
    if (reset) {
      reset.addEventListener("click", () => {
        search.value = "";
        omics.value = "";
        stage.value = "";
        type.value = "";
        wrapper.value = "";
        practice.value = "";
        currentPage = 1;
        apply();
      });
    }
    apply();
  }

  // Command builder
  const dataElement = document.getElementById("tool-data");
  if (dataElement) {
    let data;
    try {
      data = JSON.parse(dataElement.textContent);
    } catch (err) {
      data = null;
    }
    if (data && data.spec) {
      const output = document.querySelector("#command-output code");
      const rebuild = () => {
        const parts = ["biotools", "run", data.id];
        $$("[data-input]").forEach((field) => {
          const value = (field.value || "").trim();
          if (value) parts.push("-i", `${field.getAttribute("data-input")}=${value}`);
        });
        $$("[data-param]").forEach((field) => {
          const name = field.getAttribute("data-param");
          const type = field.getAttribute("data-param-type");
          if (type === "bool") {
            const value = field.checked;
            const initial = field.defaultChecked;
            if (value !== initial) parts.push("-p", `${name}=${value}`);
            return;
          }
          const value = (field.value || "").trim();
          const initial = (field.getAttribute("data-default") || "").trim();
          if (value && value !== initial) parts.push("-p", `${name}=${value}`);
        });
        output.textContent = parts.map(shellQuote).join(" ");
      };
      $$("[data-input], [data-param]").forEach((field) => {
        field.addEventListener("input", rebuild);
        field.addEventListener("change", rebuild);
      });
      const button = document.getElementById("build-command");
      if (button) button.addEventListener("click", rebuild);
      const hasInput = $$("[data-input]").some((field) => (field.value || "").trim());
      if (hasInput) rebuild();
    }
  }
})();
