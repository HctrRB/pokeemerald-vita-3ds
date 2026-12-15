/**
 * Static bilingual EN | ES player guide controller for Emerald Vita Wiki.
 * Self-contained: never imports the Web VPK Builder or fetches payload archives.
 */

const LANG_STORAGE_KEY = "emerald_vita_lang";
const CHECKLIST_STORAGE_KEY = "emerald_vita_wiki_checklist_v0.7";
const SUPPORTED_LANGS = Object.freeze(["en", "es"]);
const BASELINE = Object.freeze({ version: "v0.7", commit: "31650eaa", gameCommit: "073b46a3" });
const REPO_URL = "https://github.com/HctrRB/pokeemerald-vita-3ds";

// Sections enabled by phase; unfinished routes remain hidden until implemented.
const ENABLED_SECTIONS = Object.freeze({
  home: true,
  events: true,
  mechanics: true,
  dex: false,
  hoenn: false,
  guides: false,
  changes: false
});

const STRINGS = Object.freeze({
  en: {
    site_title: "Emerald Vita Wiki — Player Guide & Reference",
    header_badge: "WIKI · v0.7",
    skip_to_content: "Skip to content",
    nav_home: "Overview",
    nav_events: "Events",
    nav_mechanics: "Mechanics",
    nav_builder: "Web Builder",
    nav_github: "GitHub",
    nav_notice: "NOTICE.md",
    nav_menu_open: "Open navigation menu",
    nav_menu_close: "Close navigation menu",
    logo_alt: "EMERALD VITA compact logo",
    toc_title: "On this page",
    loading: "Loading guide data…",
    error_title: "Could not load wiki data",
    error_body: "Check your connection or local server path and try again.",
    retry_btn: "Retry",
    not_found_title: "Page not found",
    not_found_desc: "No wiki section matches this route:",
    not_found_recover: "Choose one of the verified sections below to continue.",
    home_kicker: "BASELINE v0.7 · GAME 073b46a3 · SITE 31650eaa",
    home_title: "Emerald Vita Player Guide",
    home_lead: "Bilingual reference for Pokémon Emerald Vita v0.7: postgame legendary events, timed wild encounters, field mechanics, and Vita options.",
    home_search_label: "Search events and mechanics",
    home_search_placeholder: "Try Jirachi, Solrock, Lilycove, Timed Encounters, EXP…",
    home_search_clear: "Clear",
    home_search_empty: "No matching event guide or mechanic was found for that query.",
    home_events_title: "Postgame Events (6 Guides · 7 Catches)",
    home_events_desc: "Spoiler-free hints followed by expandable step-by-step solutions for Jirachi, Celebi, Deoxys, Mew, Lugia, Ho-Oh, and Southern Island Latias/Latios.",
    home_events_cta: "Browse all 6 event guides →",
    home_mechanics_title: "Vita Mechanics & Options",
    home_mechanics_desc: "Timed encounter windows, Wild Chase rules, Remote PC storage, Balanced EXP Share math, PokéNav uncaught filter, and Fixed Seed.",
    home_mechanics_cta: "Read mechanics guide →",
    home_builder_title: "Need to build your VPK?",
    home_builder_desc: "Return to the browser VPK builder to package your own clean Emerald ROM locally.",
    home_builder_cta: "Open Web VPK Builder →",
    events_title: "Postgame Event Guides",
    events_lead: "Six postgame guides unlock seven additional legendary and mythical catches per save.",
    events_ferry_label: "Ferry departure",
    events_save_tip: "All six guides begin after entering the Hall of Fame. Save before each encounter.",
    events_checklist_progress: "Local checklist ({version}): {done} / {total} guides · {catches} / {maxCatches} catches tracked",
    events_checklist_note: "Optional browser-local tracker for v0.7, independent of your PS Vita save file.",
    events_checklist_reset: "Reset checklist",
    event_done_label: "Completed in this browser checklist",
    event_prereqs: "Prerequisites",
    event_optional_clues: "Optional in-game clues",
    event_hint_title: "Spoiler-free hint",
    event_solution_toggle: "Show step-by-step solution",
    event_steps: "Exact steps",
    event_retry: "If you flee or knock it out",
    event_troubleshooting: "Troubleshooting",
    event_unlocks: "Unlocks / related guides",
    event_sources: "Verified game sources",
    event_prev: "← Previous guide",
    event_next: "Next guide →",
    event_all: "All event guides",
    mechanics_title: "Vita Mechanics & Options",
    mechanics_lead: "Exact rules, clock intervals, and option defaults verified against Emerald Vita v0.7.",
    mechanics_default_label: "Default:",
    mechanics_path_label: "Menu:",
    mechanics_phases_title: "World clock intervals",
    mechanics_highlights_title: "Notable timed species",
    mechanics_col_species: "Species",
    mechanics_col_when: "Active window",
    mechanics_col_where: "Areas",
    mechanics_rules_title: "How it works",
    mechanics_sources_title: "Reference sources",
    footer_legal: "Pokémon and Pokémon Emerald are trademarks and © of Nintendo, Creatures Inc., and GAME FREAK inc. Unofficial non-commercial fan port; no ROMs, extracted game graphics, audio, or VPKs are hosted here. Multiplatform/Vita layer licensed under MIT; code derived from Emerald 3DS licensed under CC BY-NC-SA 4.0."
  },
  es: {
    site_title: "Wiki de Esmeralda Vita — Guía del Jugador y Referencia",
    header_badge: "WIKI · v0.7",
    skip_to_content: "Ir al contenido",
    nav_home: "Inicio",
    nav_events: "Eventos",
    nav_mechanics: "Mecánicas",
    nav_builder: "Generador Web",
    nav_github: "GitHub",
    nav_notice: "NOTICE.md",
    nav_menu_open: "Abrir menú de navegación",
    nav_menu_close: "Cerrar menú de navegación",
    logo_alt: "Logo compacto de ESMERALDA VITA",
    toc_title: "En esta página",
    loading: "Cargando datos de la guía…",
    error_title: "No se pudieron cargar los datos de la wiki",
    error_body: "Comprueba tu conexión o la ruta del servidor local e inténtalo de nuevo.",
    retry_btn: "Reintentar",
    not_found_title: "Página no encontrada",
    not_found_desc: "Ninguna sección de la wiki coincide con esta ruta:",
    not_found_recover: "Elige una de las secciones verificadas de abajo para continuar.",
    home_kicker: "BASE v0.7 · JUEGO 073b46a3 · SITIO 31650eaa",
    home_title: "Guía de Pokémon Esmeralda Vita",
    home_lead: "Referencia bilingüe para Pokémon Esmeralda Vita v0.7: eventos legendarios postliga, encuentros por hora, mecánicas de campo y opciones de Vita.",
    home_search_label: "Buscar en eventos y mecánicas",
    home_search_placeholder: "Prueba Jirachi, Solrock, Calagua, Encuentros por hora, EXP…",
    home_search_clear: "Limpiar",
    home_search_empty: "No se encontró ninguna guía de evento ni mecánica para esa búsqueda.",
    home_events_title: "Eventos Postliga (6 Guías · 7 Capturas)",
    home_events_desc: "Pistas sin destripes seguidas de soluciones paso a paso desplegables para Jirachi, Celebi, Deoxys, Mew, Lugia, Ho-Oh y Latias/Latios en Isla del Sur.",
    home_events_cta: "Ver las 6 guías de eventos →",
    home_mechanics_title: "Mecánicas y Opciones de Vita",
    home_mechanics_desc: "Franjas horarias de encuentros, Persecución, PC Remoto, cálculo de Repartir EXP Equilibrado, filtro sin capturar en PokéNav y Semilla Fija.",
    home_mechanics_cta: "Ver guía de mecánicas →",
    home_builder_title: "¿Necesitas generar tu VPK?",
    home_builder_desc: "Vuelve al generador web para empaquetar localmente tu propia ROM limpia de Esmeralda.",
    home_builder_cta: "Abrir Generador Web de VPK →",
    events_title: "Guías de Eventos Postliga",
    events_lead: "Seis guías postliga desbloquean siete capturas legendarias y singulares adicionales por partida.",
    events_ferry_label: "Salida del ferry",
    events_save_tip: "Las seis guías empiezan tras entrar en el Hall de la Fama. Guarda antes de cada encuentro.",
    events_checklist_progress: "Lista local ({version}): {done} / {total} guías · {catches} / {maxCatches} capturas marcadas",
    events_checklist_note: "Seguimiento opcional en este navegador para la v0.7, independiente de tu partida de PS Vita.",
    events_checklist_reset: "Reiniciar lista",
    event_done_label: "Completado en la lista local",
    event_prereqs: "Requisitos previos",
    event_optional_clues: "Pistas opcionales en el juego",
    event_hint_title: "Pista sin destripes",
    event_solution_toggle: "Mostrar solución paso a paso",
    event_steps: "Pasos exactos",
    event_retry: "Si huyes o lo debilitas",
    event_troubleshooting: "Solución de problemas",
    event_unlocks: "Desbloquea / guías relacionadas",
    event_sources: "Fuentes verificadas del juego",
    event_prev: "← Guía anterior",
    event_next: "Siguiente guía →",
    event_all: "Todas las guías de eventos",
    mechanics_title: "Mecánicas y Opciones de Vita",
    mechanics_lead: "Reglas exactas, franjas horarias y valores por defecto verificados en Esmeralda Vita v0.7.",
    mechanics_default_label: "Por defecto:",
    mechanics_path_label: "Menú:",
    mechanics_phases_title: "Franjas horarias del mundo",
    mechanics_highlights_title: "Especies destacadas por horario",
    mechanics_col_species: "Especie",
    mechanics_col_when: "Horario activo",
    mechanics_col_where: "Zonas",
    mechanics_rules_title: "Cómo funciona",
    mechanics_sources_title: "Fuentes de referencia",
    footer_legal: "Pokémon y Pokémon Edición Esmeralda son marcas registradas y © de Nintendo, Creatures Inc. y GAME FREAK inc. Proyecto fan no comercial; aquí no se alojan ROMs, gráficos extraídos, audio ni VPKs. Capa multiplataforma/Vita bajo licencia MIT; código derivado de Emerald 3DS bajo licencia CC BY-NC-SA 4.0."
  }
});

const dataCache = new Map();
const memoryChecklist = new Set();

const state = {
  lang: "en",
  searchQuery: "",
  checklist: new Set(),
  openSolutions: new Set()
};

const els = {
  skipBtn: document.getElementById("wiki-skip-btn"),
  headerBadge: document.getElementById("wiki-header-badge"),
  navList: document.getElementById("wiki-nav-list"),
  mobileNavList: document.getElementById("wiki-mobile-nav-list"),
  navToggle: document.getElementById("wiki-nav-toggle"),
  mobileDrawer: document.getElementById("wiki-mobile-drawer"),
  builderCta: document.getElementById("wiki-builder-cta"),
  main: document.getElementById("wiki-main"),
  article: document.getElementById("wiki-article"),
  railTitle: document.getElementById("wiki-rail-title"),
  railNav: document.getElementById("wiki-rail-nav"),
  railExtra: document.getElementById("wiki-rail-extra"),
  mobileToc: document.getElementById("wiki-mobile-toc"),
  mobileTocSummary: document.getElementById("wiki-mobile-toc-summary"),
  mobileTocNav: document.getElementById("wiki-mobile-toc-nav"),
  footerLinks: document.getElementById("wiki-footer-links"),
  footerLegal: document.getElementById("wiki-footer-legal")
};

function t(key, vars = null) {
  const dict = STRINGS[state.lang] || STRINGS.en;
  let text = dict[key] ?? STRINGS.en[key] ?? key;
  if (vars) {
    for (const [k, v] of Object.entries(vars)) {
      text = text.replaceAll(`{${k}}`, String(v));
    }
  }
  return text;
}

function loc(value) {
  if (value && typeof value === "object" && !Array.isArray(value)) {
    return value[state.lang] ?? value.en ?? "";
  }
  return value ?? "";
}

function normalizeText(raw) {
  return String(raw || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim();
}

function el(tag, attrs = null, children = null) {
  const node = document.createElement(tag);
  if (attrs) {
    for (const [key, val] of Object.entries(attrs)) {
      if (val === null || val === undefined || val === false) {
        continue;
      }
      if (key === "class") {
        node.className = String(val);
      } else if (key === "checked") {
        node.checked = Boolean(val);
      } else {
        node.setAttribute(key, val === true ? "" : String(val));
      }
    }
  }
  if (children !== null && children !== undefined) {
    const items = Array.isArray(children) ? children : [children];
    for (const item of items) {
      if (item === null || item === undefined) {
        continue;
      }
      if (typeof item === "string" || typeof item === "number") {
        node.appendChild(document.createTextNode(String(item)));
      } else {
        node.appendChild(item);
      }
    }
  }
  return node;
}

function clearNode(node) {
  while (node.firstChild) {
    node.removeChild(node.firstChild);
  }
}

function safeStorageGet(key) {
  try {
    return window.localStorage.getItem(key);
  } catch (_err) {
    return null;
  }
}

function safeStorageSet(key, value) {
  try {
    window.localStorage.setItem(key, value);
    return true;
  } catch (_err) {
    return false;
  }
}

function detectInitialLang() {
  try {
    const q = new URLSearchParams(window.location.search).get("lang");
    if (q && SUPPORTED_LANGS.includes(q)) {
      return q;
    }
  } catch (_err) {
    // Ignore malformed query strings.
  }
  const saved = safeStorageGet(LANG_STORAGE_KEY);
  if (saved && SUPPORTED_LANGS.includes(saved)) {
    return saved;
  }
  const nav = (navigator.language || (navigator.languages && navigator.languages[0]) || "en").toLowerCase();
  return nav.startsWith("es") ? "es" : "en";
}

function loadChecklist() {
  const raw = safeStorageGet(CHECKLIST_STORAGE_KEY);
  if (!raw) {
    return new Set(memoryChecklist);
  }
  try {
    const parsed = JSON.parse(raw);
    if (parsed && parsed.version === BASELINE.version && Array.isArray(parsed.completed)) {
      return new Set(parsed.completed.filter((item) => typeof item === "string"));
    }
  } catch (_err) {
    // Fall back to empty set on corrupt storage.
  }
  return new Set(memoryChecklist);
}

function persistChecklist() {
  memoryChecklist.clear();
  for (const id of state.checklist) {
    memoryChecklist.add(id);
  }
  safeStorageSet(
    CHECKLIST_STORAGE_KEY,
    JSON.stringify({ version: BASELINE.version, completed: Array.from(state.checklist).sort() })
  );
}

function toggleChecklistItem(eventId, checked) {
  if (checked) {
    state.checklist.add(eventId);
  } else {
    state.checklist.delete(eventId);
  }
  persistChecklist();
}

function resetChecklist() {
  state.checklist.clear();
  persistChecklist();
}

async function fetchData(name) {
  if (dataCache.has(name)) {
    return dataCache.get(name);
  }
  const url = new URL(`./data/${name}.json`, window.location.href);
  const resp = await fetch(url, { cache: "no-cache" });
  if (!resp.ok) {
    throw new Error(`HTTP ${resp.status} while loading ${name}.json`);
  }
  const json = await resp.json();
  dataCache.set(name, json);
  return json;
}

function parseRoute() {
  const raw = window.location.hash || "#/";
  const cleaned = raw.replace(/^#/, "");
  if (cleaned === "" || cleaned === "/" || cleaned === "/top") {
    return { page: "home", raw };
  }
  const parts = cleaned.split("/").filter(Boolean);
  if (parts[0] === "events" && parts.length === 1) {
    return { page: "events", raw };
  }
  if (parts[0] === "events" && parts.length === 2) {
    return { page: "event", id: decodeURIComponent(parts[1]), raw };
  }
  if (parts[0] === "mechanics" && parts.length === 1) {
    return { page: "mechanics", raw };
  }
  return { page: "not-found", raw };
}

function getNavItems() {
  const items = [
    { id: "home", href: "#/", labelKey: "nav_home" },
    { id: "events", href: "#/events", labelKey: "nav_events" },
    { id: "mechanics", href: "#/mechanics", labelKey: "nav_mechanics" }
  ];
  return items.filter((item) => ENABLED_SECTIONS[item.id]);
}

function renderChrome(activePage) {
  document.documentElement.lang = state.lang;
  document.title = t("site_title");
  els.skipBtn.textContent = t("skip_to_content");
  els.headerBadge.textContent = t("header_badge");
  els.builderCta.textContent = t("nav_builder");
  els.railTitle.textContent = t("toc_title");
  els.mobileTocSummary.textContent = t("toc_title");
  els.footerLegal.textContent = t("footer_legal");

  for (const btn of document.querySelectorAll("[data-lang-btn]")) {
    const active = btn.getAttribute("data-lang-btn") === state.lang;
    btn.setAttribute("aria-pressed", active ? "true" : "false");
  }

  for (const srcEl of document.querySelectorAll("[data-wiki-logo-source]")) {
    srcEl.setAttribute("srcset", `../assets/web/logos/logo-compact-${state.lang}.webp`);
  }
  for (const imgEl of document.querySelectorAll("[data-wiki-logo-img]")) {
    imgEl.setAttribute("src", `../assets/web/logos/logo-compact-${state.lang}.png`);
    imgEl.setAttribute("alt", t("logo_alt"));
  }

  const navItems = getNavItems();
  clearNode(els.navList);
  clearNode(els.mobileNavList);

  for (const item of navItems) {
    const isCurrent =
      (item.id === "home" && activePage === "home") ||
      (item.id === "events" && (activePage === "events" || activePage === "event")) ||
      (item.id === activePage);
    const desktopLink = el("a", {
      href: item.href,
      "aria-current": isCurrent ? "page" : null
    }, t(item.labelKey));
    els.navList.appendChild(el("li", null, desktopLink));

    const mobileLink = el("a", {
      href: item.href,
      "aria-current": isCurrent ? "page" : null
    }, t(item.labelKey));
    mobileLink.addEventListener("click", () => setDrawerOpen(false));
    els.mobileNavList.appendChild(mobileLink);
  }

  const mobileBuilder = el("a", { href: "../#builder" }, `${t("nav_builder")} →`);
  mobileBuilder.addEventListener("click", () => setDrawerOpen(false));
  els.mobileNavList.appendChild(mobileBuilder);

  clearNode(els.footerLinks);
  els.footerLinks.appendChild(el("a", { href: "../#builder" }, t("nav_builder")));
  for (const item of navItems) {
    els.footerLinks.appendChild(el("a", { href: item.href }, t(item.labelKey)));
  }
  els.footerLinks.appendChild(
    el("a", { href: REPO_URL, target: "_blank", rel: "noopener noreferrer" }, t("nav_github"))
  );
  els.footerLinks.appendChild(
    el("a", { href: `${REPO_URL}/blob/main/NOTICE.md`, target: "_blank", rel: "noopener noreferrer" }, t("nav_notice"))
  );
}

function setDrawerOpen(open) {
  els.mobileDrawer.hidden = !open;
  els.navToggle.setAttribute("aria-expanded", open ? "true" : "false");
  els.navToggle.setAttribute("aria-label", t(open ? "nav_menu_close" : "nav_menu_open"));
}

function scrollToSection(id) {
  const target = document.getElementById(id);
  if (!target) {
    return;
  }
  target.scrollIntoView({ behavior: "smooth", block: "start" });
  target.setAttribute("tabindex", "-1");
  target.focus({ preventScroll: true });
}

function setContents(tocEntries, extraNodes = []) {
  clearNode(els.railNav);
  clearNode(els.mobileTocNav);
  clearNode(els.railExtra);

  if (!tocEntries || tocEntries.length === 0) {
    els.mobileToc.hidden = true;
    els.railNav.appendChild(el("p", { class: "wiki-muted-note" }, "—"));
  } else {
    els.mobileToc.hidden = false;
    els.mobileToc.open = false;
    for (const entry of tocEntries) {
      const btnDesktop = el("button", { type: "button", class: "wiki-toc-link" }, entry.label);
      btnDesktop.addEventListener("click", () => scrollToSection(entry.id));
      els.railNav.appendChild(btnDesktop);

      const btnMobile = el("button", { type: "button", class: "wiki-toc-link" }, entry.label);
      btnMobile.addEventListener("click", () => {
        els.mobileToc.open = false;
        scrollToSection(entry.id);
      });
      els.mobileTocNav.appendChild(btnMobile);
    }
  }

  for (const node of extraNodes) {
    els.railExtra.appendChild(node);
  }
}

function checklistStats(eventsData) {
  let done = 0;
  let catches = 0;
  let maxCatches = 0;
  for (const ev of eventsData.events) {
    maxCatches += ev.catchCount;
    if (state.checklist.has(ev.id)) {
      done += 1;
      catches += ev.catchCount;
    }
  }
  return { done, total: eventsData.events.length, catches, maxCatches };
}

function buildSearchCorpus(eventsData, mechanicsData) {
  const entries = [];
  for (const ev of eventsData.events) {
    const haystack = [
      ev.id,
      loc(ev.title),
      loc(ev.subtitle),
      loc(ev.summary),
      loc(ev.location),
      loc(ev.hint),
      ...(ev.prerequisites ? loc(ev.prerequisites) : []),
      ...(ev.steps ? loc(ev.steps) : [])
    ].join(" ");
    entries.push({
      href: `#/events/${ev.id}`,
      meta: `${t("nav_events")} · ${loc(ev.subtitle)}`,
      title: loc(ev.title),
      desc: loc(ev.summary),
      norm: normalizeText(haystack)
    });
  }
  for (const sec of mechanicsData.sections) {
    const highlightText = (sec.highlights || []).map((h) => `${h.species} ${loc(h.areas)} ${loc(h.when)}`).join(" ");
    const haystack = [
      sec.id,
      loc(sec.title),
      loc(sec.optionPath),
      loc(sec.summary),
      highlightText,
      ...(sec.rules ? loc(sec.rules) : [])
    ].join(" ");
    entries.push({
      href: `#/mechanics`,
      scrollId: `sec-${sec.id}`,
      meta: `${t("nav_mechanics")} · ${loc(sec.optionPath)}`,
      title: loc(sec.title),
      desc: loc(sec.summary),
      norm: normalizeText(haystack)
    });
  }
  return entries;
}

function renderSearchResults(container, corpus, query) {
  clearNode(container);
  const needle = normalizeText(query);
  if (!needle) {
    return;
  }
  const tokens = needle.split(/\s+/).filter(Boolean);
  const hits = corpus.filter((item) => tokens.every((tok) => item.norm.includes(tok)));
  if (hits.length === 0) {
    container.appendChild(el("p", { class: "wiki-p" }, t("home_search_empty")));
    return;
  }
  for (const hit of hits.slice(0, 12)) {
    const link = el("a", { href: hit.href, class: "wiki-search-item" }, [
      el("span", { class: "wiki-search-meta" }, hit.meta),
      el("strong", null, hit.title),
      el("span", { class: "wiki-search-desc" }, hit.desc)
    ]);
    if (hit.scrollId) {
      link.addEventListener("click", () => {
        window.setTimeout(() => scrollToSection(hit.scrollId), 60);
      });
    }
    container.appendChild(link);
  }
}

async function renderHome() {
  const [eventsData, mechanicsData] = await Promise.all([fetchData("events"), fetchData("mechanics")]);
  const corpus = buildSearchCorpus(eventsData, mechanicsData);

  const searchResults = el("div", { class: "wiki-search-results", "aria-live": "polite" });
  const searchInput = el("input", {
    type: "search",
    id: "wiki-home-search",
    class: "wiki-input",
    value: state.searchQuery,
    placeholder: t("home_search_placeholder"),
    "aria-label": t("home_search_label")
  });
  const clearBtn = el("button", { type: "button", class: "wiki-btn-ghost" }, t("home_search_clear"));

  searchInput.addEventListener("input", () => {
    state.searchQuery = searchInput.value;
    renderSearchResults(searchResults, corpus, state.searchQuery);
  });
  clearBtn.addEventListener("click", () => {
    state.searchQuery = "";
    searchInput.value = "";
    renderSearchResults(searchResults, corpus, "");
    searchInput.focus();
  });

  if (state.searchQuery) {
    renderSearchResults(searchResults, corpus, state.searchQuery);
  }

  const eventChips = el("div", { class: "wiki-chip-row" });
  for (const ev of eventsData.events) {
    eventChips.appendChild(el("a", { href: `#/events/${ev.id}`, class: "wiki-chip-link" }, loc(ev.title).split(" — ")[0]));
  }

  const toc = [
    { id: "sec-home-search", label: t("home_search_label") },
    { id: "sec-home-events", label: t("home_events_title") },
    { id: "sec-home-mechanics", label: t("home_mechanics_title") },
    { id: "sec-home-builder", label: t("home_builder_title") }
  ];

  const stats = checklistStats(eventsData);
  setContents(toc, [
    el("p", { class: "wiki-muted-note" }, t("events_checklist_progress", {
      version: BASELINE.version,
      done: stats.done,
      total: stats.total,
      catches: stats.catches,
      maxCatches: stats.maxCatches
    }))
  ]);

  clearNode(els.article);
  els.article.appendChild(
    el("section", { class: "wiki-hero-block" }, [
      el("div", { class: "wiki-kicker-row" }, [
        el("span", { class: "wiki-tag wiki-tag-vita" }, t("home_kicker"))
      ]),
      el("h1", { class: "wiki-h1" }, t("home_title")),
      el("p", { class: "wiki-lead" }, t("home_lead")),
      el("div", { class: "wiki-search-card", id: "sec-home-search" }, [
        el("label", { for: "wiki-home-search", class: "wiki-search-label" }, t("home_search_label")),
        el("div", { class: "wiki-search-row" }, [searchInput, clearBtn]),
        searchResults
      ])
    ])
  );

  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-home-events" }, [
      el("h2", { class: "wiki-h2" }, t("home_events_title")),
      el("p", { class: "wiki-p" }, t("home_events_desc")),
      el("div", { style: "margin-top: 12px; margin-bottom: 14px;" }, eventChips),
      el("a", { href: "#/events", class: "wiki-link-inline" }, t("home_events_cta"))
    ])
  );

  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-home-mechanics" }, [
      el("h2", { class: "wiki-h2" }, t("home_mechanics_title")),
      el("p", { class: "wiki-p" }, t("home_mechanics_desc")),
      el("p", { class: "wiki-p", style: "margin-top: 10px;" }, [
        el("a", { href: "#/mechanics", class: "wiki-link-inline" }, t("home_mechanics_cta"))
      ])
    ])
  );

  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-home-builder" }, [
      el("div", { class: "wiki-card" }, [
        el("h2", { class: "wiki-h3" }, t("home_builder_title")),
        el("p", { class: "wiki-p" }, t("home_builder_desc")),
        el("div", null, [
          el("a", { href: "../#builder", class: "wiki-link-inline" }, t("home_builder_cta"))
        ])
      ])
    ])
  );
}

async function renderEventsIndex() {
  const data = await fetchData("events");
  const stats = checklistStats(data);

  const progressText = el("strong", null, t("events_checklist_progress", {
    version: BASELINE.version,
    done: stats.done,
    total: stats.total,
    catches: stats.catches,
    maxCatches: stats.maxCatches
  }));

  const resetBtn = el("button", { type: "button", class: "wiki-btn-ghost" }, t("events_checklist_reset"));
  resetBtn.addEventListener("click", () => {
    resetChecklist();
    renderRoute();
  });

  const grid = el("div", { class: "wiki-card-grid" });
  const toc = [];
  for (const ev of data.events) {
    toc.push({ id: `card-${ev.id}`, label: loc(ev.title) });
    const checkbox = el("input", {
      type: "checkbox",
      checked: state.checklist.has(ev.id),
      "aria-label": `${t("event_done_label")}: ${loc(ev.title)}`
    });
    checkbox.addEventListener("change", () => {
      toggleChecklistItem(ev.id, checkbox.checked);
      renderRoute();
    });

    grid.appendChild(
      el("article", { class: "wiki-card", id: `card-${ev.id}` }, [
        el("div", { class: "wiki-card-head" }, [
          el("h2", { class: "wiki-card-title" }, [
            el("a", { href: `#/events/${ev.id}`, class: "wiki-link-inline" }, loc(ev.title))
          ]),
          el("span", { class: "wiki-tag wiki-tag-vita" }, `Lv. ${ev.levels.join(" / ")}`)
        ]),
        el("p", { class: "wiki-card-sub" }, loc(ev.subtitle)),
        el("p", { class: "wiki-p" }, loc(ev.summary)),
        el("label", { class: "wiki-check-toggle" }, [
          checkbox,
          el("span", null, t("event_done_label"))
        ])
      ])
    );
  }

  setContents(toc);
  clearNode(els.article);

  els.article.appendChild(
    el("nav", { class: "wiki-breadcrumbs", "aria-label": "Breadcrumb" }, [
      el("a", { href: "#/" }, t("nav_home")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("span", null, t("nav_events"))
    ])
  );

  els.article.appendChild(
    el("section", { class: "wiki-hero-block" }, [
      el("h1", { class: "wiki-h1" }, t("events_title")),
      el("p", { class: "wiki-lead" }, t("events_lead"))
    ])
  );

  els.article.appendChild(
    el("div", { class: "wiki-callout wiki-callout-info" }, [
      el("p", { class: "wiki-p" }, loc(data.shared.postgameRequirement)),
      el("p", { class: "wiki-p" }, `${t("events_ferry_label")}: ${loc(data.shared.ferryHarbor)}. ${loc(data.shared.retrySummary)}`)
    ])
  );

  els.article.appendChild(
    el("div", { class: "wiki-checklist-bar" }, [
      el("div", null, [
        progressText,
        el("p", { class: "wiki-muted-note" }, t("events_checklist_note"))
      ]),
      resetBtn
    ])
  );

  els.article.appendChild(grid);
}

async function renderEventDetail(eventId) {
  const data = await fetchData("events");
  const idx = data.events.findIndex((ev) => ev.id === eventId);
  if (idx === -1) {
    renderNotFound(`#/events/${eventId}`);
    return;
  }
  const ev = data.events[idx];
  const prevEv = idx > 0 ? data.events[idx - 1] : null;
  const nextEv = idx < data.events.length - 1 ? data.events[idx + 1] : null;

  const toc = [
    { id: "sec-prereqs", label: t("event_prereqs") },
    { id: "sec-hint", label: t("event_hint_title") },
    { id: "sec-solution", label: t("event_steps") },
    { id: "sec-retry", label: t("event_retry") },
    { id: "sec-trouble", label: t("event_troubleshooting") },
    { id: "sec-sources", label: t("event_sources") }
  ];

  const checkbox = el("input", {
    type: "checkbox",
    checked: state.checklist.has(ev.id),
    "aria-label": `${t("event_done_label")}: ${loc(ev.title)}`
  });
  checkbox.addEventListener("change", () => {
    toggleChecklistItem(ev.id, checkbox.checked);
    renderRoute();
  });

  setContents(toc, [
    el("a", { href: "#/events", class: "wiki-link-inline" }, `← ${t("event_all")}`)
  ]);
  clearNode(els.article);

  els.article.appendChild(
    el("nav", { class: "wiki-breadcrumbs", "aria-label": "Breadcrumb" }, [
      el("a", { href: "#/" }, t("nav_home")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("a", { href: "#/events" }, t("nav_events")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("span", null, loc(ev.title))
    ])
  );

  els.article.appendChild(
    el("section", { class: "wiki-hero-block" }, [
      el("div", { class: "wiki-kicker-row" }, [
        el("span", { class: "wiki-tag wiki-tag-vita" }, loc(ev.subtitle)),
        el("span", { class: "wiki-tag" }, loc(ev.location))
      ]),
      el("h1", { class: "wiki-h1" }, loc(ev.title)),
      el("p", { class: "wiki-lead" }, loc(ev.summary))
    ])
  );

  els.article.appendChild(
    el("div", { class: "wiki-checklist-bar" }, [
      el("label", { class: "wiki-check-toggle" }, [
        checkbox,
        el("span", null, t("event_done_label"))
      ]),
      el("p", { class: "wiki-muted-note" }, t("events_checklist_note"))
    ])
  );

  const prereqList = el("ul", { class: "wiki-list" });
  for (const line of loc(ev.prerequisites)) {
    prereqList.appendChild(el("li", null, line));
  }
  const prereqSection = el("section", { class: "wiki-section", id: "sec-prereqs" }, [
    el("h2", { class: "wiki-h2" }, t("event_prereqs")),
    prereqList
  ]);

  const clues = ev.optionalClues ? loc(ev.optionalClues) : [];
  if (Array.isArray(clues) && clues.length > 0) {
    const clueList = el("ul", { class: "wiki-list" });
    for (const c of clues) {
      clueList.appendChild(el("li", null, c));
    }
    prereqSection.appendChild(el("h3", { class: "wiki-h3", style: "margin-top: 16px;" }, t("event_optional_clues")));
    prereqSection.appendChild(clueList);
  }
  els.article.appendChild(prereqSection);

  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-hint" }, [
      el("h2", { class: "wiki-h2" }, t("event_hint_title")),
      el("div", { class: "wiki-callout wiki-callout-hint" }, [
        el("p", { class: "wiki-p", style: "color: var(--text-primary);" }, loc(ev.hint))
      ])
    ])
  );

  const stepList = el("ol", { class: "wiki-list" });
  for (const step of loc(ev.steps)) {
    stepList.appendChild(el("li", null, step));
  }
  const spoilerDetails = el("details", {
    class: "wiki-spoiler",
    open: state.openSolutions.has(ev.id)
  }, [
    el("summary", null, t("event_solution_toggle")),
    stepList
  ]);
  spoilerDetails.addEventListener("toggle", () => {
    if (spoilerDetails.open) {
      state.openSolutions.add(ev.id);
    } else {
      state.openSolutions.delete(ev.id);
    }
  });
  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-solution" }, [
      el("h2", { class: "wiki-h2" }, t("event_steps")),
      spoilerDetails
    ])
  );

  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-retry" }, [
      el("h2", { class: "wiki-h2" }, t("event_retry")),
      el("p", { class: "wiki-p" }, loc(ev.retry))
    ])
  );

  const troubleList = el("ul", { class: "wiki-list" });
  for (const item of loc(ev.troubleshooting)) {
    troubleList.appendChild(el("li", null, item));
  }
  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-trouble" }, [
      el("h2", { class: "wiki-h2" }, t("event_troubleshooting")),
      troubleList
    ])
  );

  const relatedIds = [...(ev.unlocks || []), ...(ev.unlockedBy || [])];
  if (relatedIds.length > 0) {
    const chipRow = el("div", { class: "wiki-chip-row" });
    for (const relId of relatedIds) {
      const targetEv = data.events.find((x) => x.id === relId);
      if (targetEv) {
        chipRow.appendChild(el("a", { href: `#/events/${targetEv.id}`, class: "wiki-chip-link" }, loc(targetEv.title)));
      }
    }
    els.article.appendChild(
      el("section", { class: "wiki-section" }, [
        el("h2", { class: "wiki-h2" }, t("event_unlocks")),
        chipRow
      ])
    );
  }

  const srcList = el("ul", { class: "wiki-sources-list" });
  for (const src of ev.sources) {
    srcList.appendChild(el("li", null, el("code", null, src)));
  }
  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-sources" }, [
      el("h2", { class: "wiki-h2" }, t("event_sources")),
      srcList
    ])
  );

  els.article.appendChild(
    el("nav", { class: "wiki-pager-row", "aria-label": "Event navigation" }, [
      prevEv
        ? el("a", { href: `#/events/${prevEv.id}`, class: "wiki-link-inline" }, `${t("event_prev")}: ${loc(prevEv.title)}`)
        : el("a", { href: "#/events", class: "wiki-link-inline" }, `← ${t("event_all")}`),
      nextEv
        ? el("a", { href: `#/events/${nextEv.id}`, class: "wiki-link-inline" }, `${loc(nextEv.title)} · ${t("event_next")}`)
        : el("a", { href: "#/events", class: "wiki-link-inline" }, t("event_all"))
    ])
  );
}

async function renderMechanics() {
  const data = await fetchData("mechanics");
  const toc = data.sections.map((sec) => ({ id: `sec-${sec.id}`, label: loc(sec.title) }));
  toc.push({ id: "sec-mech-sources", label: t("mechanics_sources_title") });

  setContents(toc);
  clearNode(els.article);

  els.article.appendChild(
    el("nav", { class: "wiki-breadcrumbs", "aria-label": "Breadcrumb" }, [
      el("a", { href: "#/" }, t("nav_home")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("span", null, t("nav_mechanics"))
    ])
  );

  els.article.appendChild(
    el("section", { class: "wiki-hero-block" }, [
      el("h1", { class: "wiki-h1" }, t("mechanics_title")),
      el("p", { class: "wiki-lead" }, t("mechanics_lead"))
    ])
  );

  for (const sec of data.sections) {
    const sectionEl = el("section", { class: "wiki-section", id: `sec-${sec.id}` }, [
      el("div", { class: "wiki-kicker-row" }, [
        el("span", { class: "wiki-tag wiki-tag-vita" }, `${t("mechanics_path_label")} ${loc(sec.optionPath)}`),
        el("span", { class: "wiki-tag" }, `${t("mechanics_default_label")} ${loc(sec.defaultValue)}`)
      ]),
      el("h2", { class: "wiki-h2" }, loc(sec.title)),
      el("p", { class: "wiki-p" }, loc(sec.summary))
    ]);

    if (sec.phases) {
      const phaseRow = el("div", { class: "wiki-chip-row", style: "margin-bottom: 14px;" });
      for (const p of sec.phases) {
        phaseRow.appendChild(el("span", { class: "wiki-tag" }, `${loc(p.label)}: ${p.range}`));
      }
      sectionEl.appendChild(el("h3", { class: "wiki-h3", style: "margin-top: 12px;" }, t("mechanics_phases_title")));
      sectionEl.appendChild(phaseRow);
    }

    if (sec.example) {
      sectionEl.appendChild(
        el("div", { class: "wiki-callout wiki-callout-hint" }, [
          el("p", { class: "wiki-p", style: "color: var(--text-primary);" }, loc(sec.example))
        ])
      );
    }

    const ruleList = el("ul", { class: "wiki-list" });
    for (const rule of loc(sec.rules)) {
      ruleList.appendChild(el("li", null, rule));
    }
    sectionEl.appendChild(el("h3", { class: "wiki-h3", style: "margin-top: 12px;" }, t("mechanics_rules_title")));
    sectionEl.appendChild(ruleList);

    if (sec.highlights && sec.highlights.length > 0) {
      const tbody = el("tbody");
      for (const h of sec.highlights) {
        tbody.appendChild(
          el("tr", null, [
            el("td", null, el("strong", null, h.species)),
            el("td", null, loc(h.when)),
            el("td", null, loc(h.areas))
          ])
        );
      }
      sectionEl.appendChild(el("h3", { class: "wiki-h3", style: "margin-top: 16px;" }, t("mechanics_highlights_title")));
      sectionEl.appendChild(
        el("div", { class: "wiki-table-wrap" }, [
          el("table", { class: "wiki-table" }, [
            el("thead", null, el("tr", null, [
              el("th", null, t("mechanics_col_species")),
              el("th", null, t("mechanics_col_when")),
              el("th", null, t("mechanics_col_where"))
            ])),
            tbody
          ])
        ])
      );
    }

    els.article.appendChild(sectionEl);
  }

  const srcList = el("ul", { class: "wiki-sources-list" });
  for (const src of data.sources) {
    srcList.appendChild(el("li", null, el("code", null, src)));
  }
  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-mech-sources" }, [
      el("h2", { class: "wiki-h2" }, t("mechanics_sources_title")),
      srcList
    ])
  );
}

function renderNotFound(rawHash) {
  setContents([]);
  clearNode(els.article);
  els.article.appendChild(
    el("div", { class: "wiki-alert-error", role: "alert" }, [
      el("h1", { class: "wiki-h2" }, t("not_found_title")),
      el("p", { class: "wiki-p", style: "color: var(--text-primary);" }, `${t("not_found_desc")} ${rawHash}`),
      el("p", { class: "wiki-p" }, t("not_found_recover")),
      el("div", { class: "wiki-chip-row", style: "margin-top: 12px;" }, [
        el("a", { href: "#/", class: "wiki-chip-link" }, t("nav_home")),
        el("a", { href: "#/events", class: "wiki-chip-link" }, t("nav_events")),
        el("a", { href: "#/mechanics", class: "wiki-chip-link" }, t("nav_mechanics")),
        el("a", { href: "../#builder", class: "wiki-chip-link" }, t("nav_builder"))
      ])
    ])
  );
}

function renderLoadError(error) {
  setContents([]);
  clearNode(els.article);
  const retryBtn = el("button", { type: "button", class: "wiki-btn-ghost", style: "margin-top: 12px;" }, t("retry_btn"));
  retryBtn.addEventListener("click", () => {
    dataCache.clear();
    renderRoute();
  });
  els.article.appendChild(
    el("div", { class: "wiki-alert-error", role: "alert" }, [
      el("h1", { class: "wiki-h2" }, t("error_title")),
      el("p", { class: "wiki-p", style: "color: var(--text-primary);" }, t("error_body")),
      el("p", { class: "wiki-muted-note" }, error && error.message ? error.message : ""),
      retryBtn
    ])
  );
}

async function renderRoute() {
  const route = parseRoute();
  renderChrome(route.page);
  clearNode(els.article);
  els.article.appendChild(el("p", { class: "wiki-p" }, t("loading")));

  try {
    if (route.page === "home") {
      await renderHome();
    } else if (route.page === "events") {
      await renderEventsIndex();
    } else if (route.page === "event") {
      await renderEventDetail(route.id);
    } else if (route.page === "mechanics") {
      await renderMechanics();
    } else {
      renderNotFound(route.raw);
    }
  } catch (err) {
    renderLoadError(err);
  }
}

function bindEvents() {
  for (const btn of document.querySelectorAll("[data-lang-btn]")) {
    btn.addEventListener("click", () => {
      const next = btn.getAttribute("data-lang-btn");
      if (next && SUPPORTED_LANGS.includes(next) && next !== state.lang) {
        state.lang = next;
        safeStorageSet(LANG_STORAGE_KEY, next);
        renderRoute();
      }
    });
  }

  els.skipBtn.addEventListener("click", () => {
    els.main.focus();
  });

  els.navToggle.addEventListener("click", () => {
    setDrawerOpen(els.mobileDrawer.hidden);
  });

  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && !els.mobileDrawer.hidden) {
      setDrawerOpen(false);
    }
  });

  window.addEventListener("resize", () => {
    if (window.innerWidth > 1140 && !els.mobileDrawer.hidden) {
      setDrawerOpen(false);
    }
  });

  window.addEventListener("hashchange", () => {
    setDrawerOpen(false);
    renderRoute();
  });
}

function init() {
  state.lang = detectInitialLang();
  state.checklist = loadChecklist();
  bindEvents();
  renderRoute();
}

init();
