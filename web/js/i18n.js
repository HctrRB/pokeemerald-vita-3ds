/**
 * Bilingual EN | ES controller for Pokémon Emerald Vita / Esmeralda Vita.
 * Persists selection in localStorage ('emerald_vita_lang') with initial
 * detection from navigator.language, updating lang, [data-i18n], and logos.
 */

export const STORAGE_KEY = "emerald_vita_lang";
export const SUPPORTED_LANGS = Object.freeze(["en", "es"]);

export const DICTIONARY = Object.freeze({
  en: {
    doc_title: "Pokémon Emerald Vita — Native PS Vita 3D Port & Web VPK Builder",
    nav_builder: "Web Builder",
    nav_features: "Features",
    nav_gallery: "Captures",
    nav_install: "Install",
    nav_github: "GitHub",
    logo_compact_alt: "EMERALD VITA compact logo with faceted Pokéball",
    logo_hero_alt: "POKÉMON EMERALD VITA full logo",
    hero_badge_vita: "PS VITA HOMEBREW · 960×544",
    hero_badge_clean: "100% CLIENT-SIDE · ZERO ROM UPLOADS",
    hero_title: "Native 3D Voxel Port for PlayStation Vita",
    hero_lead:
      "Build your installable PS Vita VPK directly in your browser from your own English (BPEE) or Spanish (BPES) Pokémon Emerald cartridge dump. Powered by ARMv7 native C code, vitaGL HD-2D shaders, and a touch-first 960×544 UI.",
    hero_cta_build: "Build Your VPK Now",
    hero_cta_repo: "View Source on GitHub",
    meta_title_id: "Title ID",
    meta_clocks: "Clocks",
    meta_saves: "Data Path",
    meta_roms: "Supported ROMs",

    builder_kicker: "BROWSER VPK GENERATOR · PYODIDE WEB WORKER",
    builder_title: "Build pokeemerald.vpk Locally",
    builder_desc:
      "Drop your unmodified Pokémon Emerald .gba (or .zip) dump below. Every asset is extracted, verified, and packaged locally inside your browser RAM — your ROM never leaves your device.",
    payload_loading: "Checking release payload manifest…",
    payload_ready: "Release payload ready ({version}) · EN + ES",
    payload_custom: "Custom payload loaded ({name})",
    payload_missing: "No hosted payload found on this origin — load EmeraldVita-WebPayload.zip manually.",
    payload_load_btn: "Load Payload .zip",

    drop_title: "Drop your Pokémon Emerald .gba or .zip here",
    drop_sub: "Or click to browse · Clean 16 MB BPEE (USA/Europe) or BPES (Spain)",
    rom_lang_en: "Builds English VPK",
    rom_lang_es: "Builds Spanish VPK",

    opt_followers_title: "Include HeartGold/SoulSilver Follower Pokémon (followers.pak)",
    opt_followers_sub:
      "Downloads and converts 419 pinned overworld follower sprites + localized dialogue directly from jsDelivr / GitHub.",
    btn_build_vpk: "Build pokeemerald.vpk",
    btn_building: "Building VPK…",
    btn_download_again: "Download pokeemerald.vpk",

    stage_rom: "1 · ROM",
    stage_data: "2 · Data Pak",
    stage_scenery: "3 · 3D & UI",
    stage_verify: "4 · VPK",

    result_ready_title: "pokeemerald.vpk Ready to Install",
    stat_vpk_size: "VPK Size",
    stat_language: "Build Language",
    stat_data_abi: "Engine ABI",
    stat_pak_entries: "Pak Entries",
    stat_followers: "Followers",
    stat_followers_included: "{count} sprites",
    stat_followers_skipped: "Not included",

    side_roms_title: "Supported Cartridges",
    side_rom_en_label: "USA / Europe (English)",
    side_rom_es_label: "Spain (Español)",
    side_privacy:
      "Zero Nintendo assets are hosted or transmitted. Your cartridge bytes stay strictly inside a local WebAssembly worker and are cleared from memory once your VPK finishes.",

    err_rom_wrong_game_title: "Unsupported Pokémon Cartridge",
    err_rom_modified_title: "Modified or Bad ROM Dump",
    err_rom_generic_title: "Cannot Build From This File",
    err_build_failed_title: "VPK Build Stopped",

    feat_kicker: "ENGINE ARCHITECTURE · CORTEX-A9 × SGX543MP4+",
    feat_title: "Built Natively for PS Vita Hardware",
    feat_desc:
      "Not a GBA emulator: compiled straight to native ARMv7 machine code across all three user CPU cores with custom CG shaders.",
    feat_1_tag: "VOXEL + HD-2D",
    feat_1_title: "Live 3D Voxel Overworld",
    feat_1_desc:
      "Real-time 3D relief, buildings, water reflections, sun/moon light shafts, night street lamps, swaying foliage, and optional 30/60 FPS HD-2D post-processing.",
    feat_2_tag: "960×544 TOUCH UI",
    feat_2_title: "Native OLED Touch Interface",
    feat_2_desc:
      "Full 16:9 touch & button UI for Party, Pokédex, Bag, PC Boxes, PokéNav, Marts, and Battle HUD with 6 selectable themes including classic GBA.",
    feat_3_tag: "3D BATTLES & QOL",
    feat_3_title: "3D Battles, Wilds & Followers",
    feat_3_desc:
      "Dynamic 3D battle stages from the surrounding map, visible wandering wild Pokémon, HGSS followers, physical/special split, and Nuzlocke suite.",

    gal_kicker: "NATIVE FRAMEBUFFER · 960×544",
    gal_title: "PS Vita Hardware Captures",
    gal_desc:
      "Direct 960×544 captures comparing 3D HD-2D, 3D Normal, and Classic 2D modes alongside the live 3D voxel overworld and native OLED touch menus.",
    gal_filter_all: "All (11)",
    gal_filter_modes: "Visual Modes (3)",
    gal_filter_world: "3D Overworld (3)",
    gal_filter_ui: "Touch UI (5)",
    gal_cap_1: "3D HD-2D · Rustboro Sun & DoF",
    gal_cap_2: "3D Normal · Rustboro Voxel City",
    gal_cap_3: "Classic 2D · Native 16:9 View",
    gal_cap_4: "25° Camera · Water & Wild Tentacool",
    gal_cap_5: "Route 119 · Rain, Bridge & Waterfall",
    gal_cap_6: "Route 102 · 3D Forest & Wild Torchic",
    gal_cap_7: "START Hub · Route 102 Overworld",
    gal_cap_8: "START Hub · Rustboro City",
    gal_cap_9: "Pokémon Party · Profile & Moves",
    gal_cap_10: "Bag · Pockets & Item Preview",
    gal_cap_11: "Hoenn Pokédex · Entry & Cry Meter",
    gal_prev: "Previous capture",
    gal_next: "Next capture",
    gal_close: "Close viewer",

    inst_kicker: "SETUP & MEMORY CARD · PKEM00001",
    inst_title: "PS Vita Installation Guide",
    inst_desc:
      "Requires a PS Vita on HENkaku / Ensō with VitaShell and the libshacccg.suprx shader compiler.",
    step_1_title: "Verify libshacccg.suprx",
    step_1_desc:
      "Ensure ur0:data/libshacccg.suprx is installed on your console. If missing, run ShaRKBR33D once on your Vita before launching.",
    step_2_title: "Transfer & Install via VitaShell",
    step_2_desc:
      "Copy pokeemerald.vpk over USB or FTP in VitaShell and press Cross (✕) to install (keep Enable unsafe homebrew active in HENkaku settings).",
    step_3_title: "Launch Emerald Vita",
    step_3_desc:
      "Open the Emerald Vita bubble from LiveArea. Saves, configuration, and optional telemetry logs are stored in ux0:data/POKEVITA/.",
    tree_title: "Memory Card Layout",

    footer_legal:
      "Pokémon and Pokémon Emerald are trademarks and © of Nintendo, Creatures Inc., and GAME FREAK inc. Unofficial non-commercial fan port; not affiliated with or endorsed by rights holders. No ROMs, extracted game graphics, audio, or prebuilt VPKs are hosted or distributed here. Multiplatform/Vita layer licensed under MIT; code derived from Emerald 3DS licensed under CC BY-NC-SA 4.0."
  },
  es: {
    doc_title: "Pokémon Esmeralda Vita — Port Nativo 3D para PS Vita y Generador Web de VPK",
    nav_builder: "Generador Web",
    nav_features: "Características",
    nav_gallery: "Capturas",
    nav_install: "Instalación",
    nav_github: "GitHub",
    logo_compact_alt: "Logo compacto ESMERALDA VITA en español con Pokéball facetada",
    logo_hero_alt: "Logo completo POKÉMON ESMERALDA VITA en español",
    hero_badge_vita: "PS VITA HOMEBREW · 960×544",
    hero_badge_clean: "100% EN NAVEGADOR · CERO SUBIDA DE ROM",
    hero_title: "Port Nativo 3D Voxel para PlayStation Vita",
    hero_lead:
      "Genera tu paquete instalable .vpk para PS Vita directamente en el navegador a partir del volcado limpio de tu cartucho de Pokémon Esmeralda en español (BPES) o inglés (BPEE). Código C nativo ARMv7, shaders HD-2D en vitaGL e interfaz táctil a 960×544.",
    hero_cta_build: "Generar tu VPK Ahora",
    hero_cta_repo: "Ver Código en GitHub",
    meta_title_id: "Title ID",
    meta_clocks: "Frecuencias",
    meta_saves: "Datos y Partidas",
    meta_roms: "ROMs Soportadas",

    builder_kicker: "GENERADOR WEB DE VPK · PYODIDE WEB WORKER",
    builder_title: "Construye pokeemerald.vpk en Local",
    builder_desc:
      "Arrastra tu volcado limpio .gba (o .zip) de Pokémon Esmeralda. Todos los datos se extraen, verifican y empaquetan localmente en la memoria de tu navegador: tu ROM jamás sale de tu dispositivo.",
    payload_loading: "Comprobando manifiesto del paquete base…",
    payload_ready: "Paquete base listo ({version}) · EN + ES",
    payload_custom: "Paquete manual cargado ({name})",
    payload_missing: "No hay paquete base alojado en este origen — carga EmeraldVita-WebPayload.zip manualmente.",
    payload_load_btn: "Cargar Payload .zip",

    drop_title: "Arrastra aquí tu ROM .gba o .zip de Pokémon Esmeralda",
    drop_sub: "O haz clic para elegir archivo · Volcado limpio de 16 MB BPES (España) o BPEE (EE. UU./Europa)",
    rom_lang_en: "Genera VPK en Inglés",
    rom_lang_es: "Genera VPK en Español",

    opt_followers_title: "Incluir acompañantes Pokémon de HeartGold/SoulSilver (followers.pak)",
    opt_followers_sub:
      "Descarga y convierte al vuelo los 419 sprites de acompañantes y diálogos traducidos desde jsDelivr / GitHub.",
    btn_build_vpk: "Generar pokeemerald.vpk",
    btn_building: "Generando VPK…",
    btn_download_again: "Descargar pokeemerald.vpk",

    stage_rom: "1 · ROM",
    stage_data: "2 · Datos Pak",
    stage_scenery: "3 · 3D e Interfaz",
    stage_verify: "4 · Paquete VPK",

    result_ready_title: "pokeemerald.vpk Listo para Instalar",
    stat_vpk_size: "Tamaño VPK",
    stat_language: "Idioma del VPK",
    stat_data_abi: "ABI del Motor",
    stat_pak_entries: "Archivos Pak",
    stat_followers: "Acompañantes",
    stat_followers_included: "{count} sprites",
    stat_followers_skipped: "No incluidos",

    side_roms_title: "Cartuchos Soportados",
    side_rom_en_label: "EE. UU. / Europa (Inglés)",
    side_rom_es_label: "España (Español)",
    side_privacy:
      "No se aloja ni transmite ningún recurso de Nintendo. Los bytes de tu cartucho se procesan exclusivamente dentro de un Worker WebAssembly local y se liberan al terminar.",

    err_rom_wrong_game_title: "Cartucho Pokémon No Soportado",
    err_rom_modified_title: "ROM Modificada o Volcado Incorrecto",
    err_rom_generic_title: "No Se Puede Usar Este Archivo",
    err_build_failed_title: "Generación de VPK Detenida",

    feat_kicker: "ARQUITECTURA DEL MOTOR · CORTEX-A9 × SGX543MP4+",
    feat_title: "Diseñado Nativamente para el Hardware de PS Vita",
    feat_desc:
      "No es un emulador de GBA: el código C del juego corre compilado en ARMv7 repartido en los tres núcleos de usuario con shaders CG propios.",
    feat_1_tag: "VOXEL + HD-2D",
    feat_1_title: "Mundo Exterior Voxel 3D en Vivo",
    feat_1_desc:
      "Relieve 3D, edificios, reflejos en agua, rayos de sol y luna, farolas nocturnas, vegetación animada y postprocesado HD-2D opcional a 30 o 60 FPS.",
    feat_2_tag: "INTERFAZ TÁCTIL 960×544",
    feat_2_title: "Interfaz Nativa OLED Táctil",
    feat_2_desc:
      "Menús 16:9 táctiles y con botones para Equipo, Pokédex, Mochila, Cajas del PC, PokéNav, Tiendas y Combate, con 6 temas visuales incluido GBA clásico.",
    feat_3_tag: "COMBATES 3D Y MEJORAS",
    feat_3_title: "Combates 3D, Salvajes y Acompañantes",
    feat_3_desc:
      "Escenarios de combate 3D tomados del mapa actual, Pokémon salvajes visibles caminando, acompañantes HGSS, división físico/especial y modo Nuzlocke.",

    gal_kicker: "FRAMEBUFFER NATIVO · 960×544",
    gal_title: "Capturas Reales en PS Vita",
    gal_desc:
      "Capturas directas a resolución nativa 960×544 comparando los modos 3D HD-2D, 3D Normal y 2D Clásico junto al mundo voxel 3D y la interfaz táctil.",
    gal_filter_all: "Todas (11)",
    gal_filter_modes: "Modos Visuales (3)",
    gal_filter_world: "Mundo 3D (3)",
    gal_filter_ui: "Interfaz Táctil (5)",
    gal_cap_1: "3D HD-2D · Ciudad Férrica e Iluminación",
    gal_cap_2: "3D Normal · Ciudad Férrica Voxel",
    gal_cap_3: "2D Clásico · Vista Panorámica 16:9",
    gal_cap_4: "Cámara 25° · Reflejos y Salvajes en Agua",
    gal_cap_5: "Ruta 119 · Lluvia, Puente y Cascada",
    gal_cap_6: "Ruta 102 · Bosque 3D y Torchic Salvaje",
    gal_cap_7: "Menú START y Hub · Ruta 102",
    gal_cap_8: "Menú START y Hub · Ciudad Férrica",
    gal_cap_9: "Equipo Pokémon · Perfil y Movimientos",
    gal_cap_10: "Mochila · Bolsillos y Vista Previa",
    gal_cap_11: "Pokédex de Hoenn · Ficha y Grito",
    gal_prev: "Captura anterior",
    gal_next: "Siguiente captura",
    gal_close: "Cerrar visor",

    inst_kicker: "INSTALACIÓN Y TARJETA DE MEMORIA · PKEM00001",
    inst_title: "Guía de Instalación en PS Vita",
    inst_desc:
      "Requiere una PS Vita con HENkaku / Ensō, VitaShell y el compilador de shaders libshacccg.suprx.",
    step_1_title: "Verifica libshacccg.suprx",
    step_1_desc:
      "Comprueba que existe ur0:data/libshacccg.suprx en tu consola. Si falta, ejecuta ShaRKBR33D una sola vez antes de abrir el juego.",
    step_2_title: "Copia e Instala con VitaShell",
    step_2_desc:
      "Transfiere pokeemerald.vpk por USB o FTP desde VitaShell y pulsa Equis (✕) para instalarlo (con Enable unsafe homebrew activado en HENkaku).",
    step_3_title: "Inicia Emerald Vita",
    step_3_desc:
      "Abre la burbuja Emerald Vita desde LiveArea. Las partidas guardadas y ajustes se almacenan en ux0:data/POKEVITA/.",
    tree_title: "Estructura en Tarjeta de Memoria",

    footer_legal:
      "Pokémon y Pokémon Edición Esmeralda son marcas registradas y © de Nintendo, Creatures Inc. y GAME FREAK inc. Proyecto fan no comercial sin afiliación ni respaldo de los titulares. No se alojan ni distribuyen ROMs, gráficos extraídos, audio ni archivos VPK precompilados. Capa multiplataforma/Vita bajo licencia MIT; código derivado de Emerald 3DS bajo licencia CC BY-NC-SA 4.0."
  }
});

export function detectInitialLang() {
  try {
    const saved = window.localStorage.getItem(STORAGE_KEY);
    if (saved && SUPPORTED_LANGS.includes(saved)) {
      return saved;
    }
  } catch (_err) {
    // Ignore restricted storage environments.
  }
  const nav = (navigator.language || (navigator.languages && navigator.languages[0]) || "en").toLowerCase();
  return nav.startsWith("es") ? "es" : "en";
}

export function t(lang, key, vars = null) {
  const table = DICTIONARY[lang] || DICTIONARY.en;
  let str = table[key] ?? DICTIONARY.en[key] ?? key;
  if (vars) {
    for (const [k, v] of Object.entries(vars)) {
      str = str.replaceAll(`{${k}}`, String(v));
    }
  }
  return str;
}

function updateBrandLogos(lang) {
  const safeLang = SUPPORTED_LANGS.includes(lang) ? lang : "en";
  for (const kind of ["compact", "full"]) {
    const webpEls = document.querySelectorAll(`[data-logo-source="${kind}-webp"]`);
    for (const el of webpEls) {
      el.setAttribute("srcset", `assets/web/logos/logo-${kind}-${safeLang}.webp`);
    }
    const imgEls = document.querySelectorAll(`[data-logo-img="${kind}"]`);
    for (const img of imgEls) {
      img.setAttribute("src", `assets/web/logos/logo-${kind}-${safeLang}.png`);
      img.setAttribute("alt", t(safeLang, kind === "compact" ? "logo_compact_alt" : "logo_hero_alt"));
    }
  }
}

export function applyLanguage(lang, onChanged = null) {
  const next = SUPPORTED_LANGS.includes(lang) ? lang : "en";
  try {
    window.localStorage.setItem(STORAGE_KEY, next);
  } catch (_err) {
    // Ignore storage write errors in private contexts.
  }

  document.documentElement.lang = next;
  document.title = t(next, "doc_title");

  for (const node of document.querySelectorAll("[data-i18n]")) {
    const key = node.getAttribute("data-i18n");
    if (key) {
      node.textContent = t(next, key);
    }
  }

  for (const node of document.querySelectorAll("[data-i18n-alt]")) {
    const key = node.getAttribute("data-i18n-alt");
    if (key) {
      node.setAttribute("alt", t(next, key));
    }
  }

  for (const node of document.querySelectorAll("[data-i18n-aria]")) {
    const key = node.getAttribute("data-i18n-aria");
    if (key) {
      node.setAttribute("aria-label", t(next, key));
    }
  }

  for (const btn of document.querySelectorAll("[data-lang-btn]")) {
    const isSelected = btn.getAttribute("data-lang-btn") === next;
    btn.setAttribute("aria-pressed", isSelected ? "true" : "false");
  }

  updateBrandLogos(next);

  if (typeof onChanged === "function") {
    onChanged(next);
  }
  return next;
}
