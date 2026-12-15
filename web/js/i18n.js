/**
 * Bilingual EN | ES controller for Pokémon Emerald Vita / Esmeralda Vita.
 * Persists selection in localStorage ('emerald_vita_lang') with initial
 * detection from navigator.language, updating lang, [data-i18n], and logos.
 */

export const STORAGE_KEY = "emerald_vita_lang";
export const SUPPORTED_LANGS = Object.freeze(["en", "es"]);

export const DICTIONARY = Object.freeze({
  en: {
    doc_title: "Pokémon Emerald Vita — Hoenn in 3D Voxels for PS Vita & Web VPK Builder",
    nav_builder: "Web Builder",
    nav_wiki: "Wiki",
    nav_wiki_aria: "Wiki (opens in a new tab)",
    nav_features: "Features",
    nav_gallery: "Captures",
    nav_install: "Install",
    nav_github: "GitHub",
    nav_cta: "Build VPK",
    nav_menu_open: "Open navigation menu",
    nav_menu_close: "Close navigation menu",
    port_switch_aria: "Switch between PS Vita ports",
    port_emerald: "Emerald",
    port_firered: "FireRed",
    logo_compact_alt: "EMERALD VITA compact logo with faceted Pokéball",
    logo_hero_alt: "POKÉMON EMERALD VITA full logo",
    hero_badge_vita: "HOENN REIMAGINED IN 3D · PS VITA",
    hero_badge_clean: "100% LOCAL · NO ROM UPLOADS",
    hero_title: "Return to Hoenn in Living 3D",
    hero_lead:
      "Explore Pokémon Emerald's tropical region like never before: sunlit 3D voxel cities, rain-swept routes, roaming wild Pokémon, 3D battles, and your partner walking right behind you. Build a PS Vita VPK in your browser in English, Spanish, French, Italian or Brazilian Portuguese. Select Brazilian Portuguese after loading a clean English BPEE dump.",
    hero_cta_build: "Build Your VPK Now",
    hero_cta_wiki: "Player Wiki",
    hero_cta_features: "Explore Hoenn",
    hero_step_1: "Drop your clean .gba / .zip",
    hero_step_2: "Build VPK in your browser",
    hero_step_3: "Install via VitaShell",
    showcase_pill: "HOENN · PS VITA",
    showcase_tag: "3D · HD-2D · 2D",
    hero_tab_hd2d: "HD-2D",
    hero_tab_voxel: "Voxel 3D",
    hero_tab_classic: "Classic 2D",
    hero_tab_ui: "Touch UI",
    hero_showcase_all: "All 11 captures →",

    builder_kicker: "BROWSER VPK GENERATOR · PYODIDE WEB WORKER",
    builder_title: "Build pokeemerald.vpk Locally",
    builder_desc:
      "Drop your unmodified Pokémon Emerald .gba (or .zip) dump below, legally obtained from a physical cartridge you own. Every asset is extracted, verified, and packaged locally inside your browser RAM — your ROM never leaves your device.",
    payload_loading: "Checking release payload manifest…",
    payload_ready: "Release payload ready ({version})",
    payload_custom: "Custom payload loaded ({name})",
    payload_missing: "No hosted payload found on this origin — load EmeraldVita-WebPayload.zip manually.",
    payload_load_btn: "Load Payload .zip",
    release_label: "CURRENT GAME RELEASE",
    release_syncing: "Synced with GitHub Releases",
    release_synced: "GitHub Release",
    release_btn: "View Release ↗",

    drop_title: "Drop your Pokémon Emerald .gba or .zip here",
    drop_sub: "Or click to browse · Clean 16 MB BPEE (USA/Europe) / BPES (Spain) / BPEF / BPEI",
    drop_pt_hint: "For Brazilian Portuguese, load an English BPEE dump and choose Português (Brasil) under Game language.",
    build_locale: "Game language",
    rom_lang_pt_br: "Builds Brazilian Portuguese VPK",
    rom_lang_en: "Builds English VPK",
    rom_lang_es: "Builds Spanish VPK",
    rom_lang_fr: "Builds French VPK",
    rom_lang_it: "Builds Italian VPK",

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
    side_rom_en_label: "USA / Europe (English or Brazilian Portuguese)",
    side_rom_es_label: "Spain (Español)",
    side_rom_fr_label: "France (French)",
    side_rom_it_label: "Italy (Italian)",
    side_flow_title: "Local Packaging Pipeline",
    side_flow_1: "Verifies cartridge header & clean SHA-1 in your browser.",
    side_flow_2: "Extracts assets & rebuilds 3D scenery and UI inside Pyodide WASM.",
    side_flow_3: "Outputs an install-ready pokeemerald.vpk for VitaShell.",
    side_privacy:
      "Zero Nintendo assets are hosted or transmitted. Your cartridge bytes stay strictly inside a local WebAssembly worker and are cleared from memory once your VPK finishes.",

    err_rom_wrong_game_title: "Unsupported Pokémon Cartridge",
    err_rom_modified_title: "Modified or Bad ROM Dump",
    err_rom_generic_title: "Cannot Build From This File",
    err_build_failed_title: "VPK Build Stopped",

    feat_kicker: "THE HOENN EXPERIENCE · POKÉMON EMERALD",
    feat_title: "A Classic Adventure Rebuilt in 3D",
    feat_desc:
      "Every town, route, cave, and sea lane of Hoenn comes alive as a 3D voxel diorama—faithful to Pokémon Emerald at heart, enriched with modern visual modes, touch menus, and quality-of-life extras.",
    feat_1_tag: "VOXEL WORLD · HOENN",
    feat_1_title: "Hoenn Built in 3D Voxels",
    feat_1_desc:
      "Walk through Littleroot, Rustboro, and Sootopolis with real depth, 3D buildings, shimmering water reflections, and smooth exploration—or switch anytime to Classic 2D widescreen.",
    feat_1_c1: "3D Voxel Cities",
    feat_1_c2: "Water Reflections",
    feat_1_c3: "Classic 2D Mode",
    feat_hd2d_tag: "HD-2D · ATMOSPHERE",
    feat_hd2d_title: "HD-2D Lighting & Diorama Camera",
    feat_hd2d_desc:
      "Golden sunlight through tall grass, soft miniature depth of field, glowing night street lamps, fireflies, swaying trees, and an angled 25° camera that turns Hoenn into a living tabletop world.",
    feat_hd2d_c1: "Miniature DoF",
    feat_hd2d_c2: "Sun & Night Glow",
    feat_hd2d_c3: "25° / 35° Camera",
    feat_fly_tag: "HM FLY · SKIES OF HOENN",
    feat_fly_title: "Soar Above Hoenn with 3D Fly",
    feat_fly_desc:
      "Take to the skies whenever you use Fly: the camera rises above rooftops and forests, gliding through drifting clouds all the way to your next city or Pokémon Center.",
    feat_fly_c1: "Aerial Ascent",
    feat_fly_c2: "Drifting Clouds",
    feat_fly_c3: "Seamless Landing",
    feat_2_tag: "TOUCH MENUS · 6 THEMES",
    feat_2_title: "Redesigned Touch UI & 6 Skins",
    feat_2_desc:
      "Manage your Party, Hoenn Pokédex, Bag, PC Boxes, PokéNav, Marts, and Battle HUD with touch or buttons—styled with 6 switchable themes including the nostalgic GBA Classic skin.",
    feat_2_c1: "6 Visual Themes",
    feat_2_c2: "Touch + Buttons",
    feat_2_c3: "PC & Battle HUD",
    feat_3_tag: "POKÉMON · 3D BATTLES",
    feat_3_title: "3D Battles, Wild Pokémon & Followers",
    feat_3_desc:
      "Spot wild Pokémon roaming routes and waterways before battle, glide into 3D battle arenas built from your surroundings, and travel Hoenn with 419 optional HeartGold/SoulSilver followers at your heels.",
    feat_3_c1: "3D Battle Stages",
    feat_3_c2: "Roaming Wilds",
    feat_3_c3: "419 Followers",
    feat_qol_tag: "DAY & NIGHT · EXTRAS",
    feat_qol_title: "Living Clock, Weather & Trainer Extras",
    feat_qol_desc:
      "Experience Hoenn from dawn to starlit night with time-based encounters, ambient rain, wind, caves, and crickets—plus Physical/Special split, Infinite TMs, Fast-Forward, IV/EV stats, and Nuzlocke mode.",
    feat_qol_c1: "Ambient Sound",
    feat_qol_c2: "Phys/Spec Split",
    feat_qol_c3: "Nuzlocke & 3 Saves",

    gal_kicker: "POSTCARDS FROM HOENN",
    gal_title: "See Hoenn in Action",
    gal_desc:
      "In-game screenshots comparing HD-2D, Voxel 3D, and Classic 2D visual modes alongside rain-soaked routes, roaming Pokémon, and the redesigned touch menus.",
    gal_filter_all: "All (11)",
    gal_filter_modes: "Visual Modes (3)",
    gal_filter_world: "3D Overworld (3)",
    gal_filter_ui: "Touch UI (5)",
    gal_cap_1: "HD-2D · Sunlit Rustboro City",
    gal_cap_2: "Voxel 3D · Rustboro City",
    gal_cap_3: "Classic 2D · Widescreen View",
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
      "Pokémon and Pokémon Emerald are trademarks and © of Nintendo, Creatures Inc., and GAME FREAK inc. Unofficial non-commercial fan port; not affiliated with or endorsed by rights holders. No ROMs, extracted game graphics, audio, or prebuilt VPKs are hosted or distributed here. Use this builder only with a backup legally dumped from your own physical cartridge; this project does not condone piracy, provides no ROM links, and generated VPKs must not be shared or redistributed. Multiplatform/Vita layer licensed under MIT; code derived from Emerald 3DS licensed under CC BY-NC-SA 4.0."
  },
  es: {
    doc_title: "Pokémon Esmeralda Vita — Hoenn en Voxels 3D para PS Vita y Generador Web de VPK",
    nav_builder: "Generador Web",
    nav_wiki: "Wiki",
    nav_wiki_aria: "Wiki (se abre en una pestaña nueva)",
    nav_features: "Características",
    nav_gallery: "Capturas",
    nav_install: "Instalación",
    nav_github: "GitHub",
    nav_cta: "Generar VPK",
    nav_menu_open: "Abrir menú de navegación",
    nav_menu_close: "Cerrar menú de navegación",
    port_switch_aria: "Cambiar entre ports de PS Vita",
    port_emerald: "Esmeralda",
    port_firered: "Rojo Fuego",
    logo_compact_alt: "Logo compacto ESMERALDA VITA en español con Pokéball facetada",
    logo_hero_alt: "Logo completo POKÉMON ESMERALDA VITA en español",
    hero_badge_vita: "HOENN REIMAGINADO EN 3D · PS VITA",
    hero_badge_clean: "100% EN LOCAL · CERO SUBIDAS",
    hero_title: "Vuelve a Hoenn en un Mundo 3D Vivo",
    hero_lead:
      "Recorre la región tropical de Hoenn como nunca antes: ciudades voxel en 3D bañadas por el sol, rutas bajo la lluvia, Pokémon salvajes libres por el campo, combates en 3D y tu compañero caminando detrás de ti. Genera un VPK para PS Vita en inglés, español, francés, italiano o portugués de Brasil. Para jugar en portugués de Brasil, carga un volcado inglés BPEE y selecciona el idioma.",
    hero_cta_build: "Generar tu VPK Ahora",
    hero_cta_wiki: "Wiki del Jugador",
    hero_cta_features: "Explorar Hoenn",
    hero_step_1: "Arrastra tu .gba / .zip limpio",
    hero_step_2: "Genera el VPK en el navegador",
    hero_step_3: "Instala desde VitaShell",
    showcase_pill: "HOENN · PS VITA",
    showcase_tag: "3D · HD-2D · 2D",
    hero_tab_hd2d: "HD-2D",
    hero_tab_voxel: "Voxel 3D",
    hero_tab_classic: "2D Clásico",
    hero_tab_ui: "UI Táctil",
    hero_showcase_all: "Ver las 11 capturas →",

    builder_kicker: "GENERADOR WEB DE VPK · PYODIDE WEB WORKER",
    builder_title: "Construye pokeemerald.vpk en Local",
    builder_desc:
      "Arrastra tu volcado limpio .gba (o .zip) de Pokémon Esmeralda, obtenido legalmente de un cartucho original de tu propiedad. Todos los datos se extraen, verifican y empaquetan localmente en la memoria de tu navegador: tu ROM jamás sale de tu dispositivo.",
    payload_loading: "Comprobando manifiesto del paquete base…",
    payload_ready: "Paquete base listo ({version})",
    payload_custom: "Paquete manual cargado ({name})",
    payload_missing: "No hay paquete base alojado en este origen — carga EmeraldVita-WebPayload.zip manualmente.",
    payload_load_btn: "Cargar Payload .zip",
    release_label: "VERSIÓN ACTUAL DEL JUEGO",
    release_syncing: "Sincronizado con GitHub Releases",
    release_synced: "Versión en GitHub",
    release_btn: "Ver Release ↗",

    drop_title: "Arrastra aquí tu ROM .gba o .zip de Pokémon Esmeralda",
    drop_sub: "O haz clic para elegir archivo · Volcado limpio de 16 MB BPES (España) / BPEE (EE. UU./Europa) / BPEF / BPEI",
    drop_pt_hint: "Para jugar en portugués de Brasil, carga un volcado inglés BPEE y elige Português (Brasil) en Idioma del juego.",
    build_locale: "Idioma del juego",
    rom_lang_pt_br: "Genera VPK en portugués de Brasil",
    rom_lang_en: "Genera VPK en Inglés",
    rom_lang_es: "Genera VPK en Español",
    rom_lang_fr: "Genera VPK en francés",
    rom_lang_it: "Genera VPK en italiano",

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
    side_rom_en_label: "EE. UU. / Europa (inglés o portugués de Brasil)",
    side_rom_es_label: "España (Español)",
    side_rom_fr_label: "Francia (francés)",
    side_rom_it_label: "Italia (italiano)",
    side_flow_title: "Cómo Funciona en Local",
    side_flow_1: "Verifica la cabecera y el SHA-1 limpio dentro del navegador.",
    side_flow_2: "Extrae recursos y reconstruye mundo 3D e interfaz en Pyodide WASM.",
    side_flow_3: "Genera un pokeemerald.vpk listo para instalar en VitaShell.",
    side_privacy:
      "No se aloja ni transmite ningún recurso de Nintendo. Los bytes de tu cartucho se procesan exclusivamente dentro de un Worker WebAssembly local y se liberan al terminar.",

    err_rom_wrong_game_title: "Cartucho Pokémon No Soportado",
    err_rom_modified_title: "ROM Modificada o Volcado Incorrecto",
    err_rom_generic_title: "No Se Puede Usar Este Archivo",
    err_build_failed_title: "Generación de VPK Detenida",

    feat_kicker: "LA EXPERIENCIA HOENN · POKÉMON ESMERALDA",
    feat_title: "Una Aventura Clásica Reconstruida en 3D",
    feat_desc:
      "Cada ciudad, ruta, cueva y mar de Hoenn cobra vida como un diorama voxel en 3D: fiel al corazón de Pokémon Esmeralda, enriquecido con nuevos modos visuales, menús táctiles y mejoras de calidad de vida.",
    feat_1_tag: "MUNDO VOXEL · HOENN",
    feat_1_title: "Hoenn Construido en Voxels 3D",
    feat_1_desc:
      "Recorre Villa Raíz, Ciudad Férrica o Arrecípolis con relieve real, edificios en 3D, reflejos en el agua y exploración fluida, o cambia al instante al modo 2D clásico panorámico.",
    feat_1_c1: "Ciudades Voxel 3D",
    feat_1_c2: "Reflejos en Agua",
    feat_1_c3: "Modo 2D Clásico",
    feat_hd2d_tag: "HD-2D · ATMÓSFERA",
    feat_hd2d_title: "Iluminación HD-2D y Cámara Diorama",
    feat_hd2d_desc:
      "Rayos de sol sobre la hierba alta, desenfoque de maqueta, farolas encendidas al anochecer, luciérnagas, árboles mecidos por el viento y cámara inclinada a 25° que convierten Hoenn en un diorama vivo.",
    feat_hd2d_c1: "Enfoque Maqueta",
    feat_hd2d_c2: "Luz Solar y Nocturna",
    feat_hd2d_c3: "Cámara 25° / 35°",
    feat_fly_tag: "MO VUELO · CIELOS DE HOENN",
    feat_fly_title: "Surca los Cielos de Hoenn en 3D",
    feat_fly_desc:
      "Alza el vuelo cada vez que uses la MO Vuelo: la cámara se eleva sobre tejados y bosques atravesando capas de nubes hasta aterrizar en tu siguiente ciudad o Centro Pokémon.",
    feat_fly_c1: "Ascenso Aéreo",
    feat_fly_c2: "Nubes en Capas",
    feat_fly_c3: "Aterrizaje Fluido",
    feat_2_tag: "MENÚS TÁCTILES · 6 TEMAS",
    feat_2_title: "Interfaz Táctil Rediseñada y 6 Temas",
    feat_2_desc:
      "Gestiona tu Equipo, la Pokédex de Hoenn, la Mochila, las Cajas del PC, el PokéNav, las Tiendas y los combates con toque o botones, con 6 temas visuales incluido el estilo GBA Clásico.",
    feat_2_c1: "6 Temas Visuales",
    feat_2_c2: "Táctil + Botones",
    feat_2_c3: "PC y Combate",
    feat_3_tag: "POKÉMON · COMBATES 3D",
    feat_3_title: "Combates 3D, Salvajes y Acompañantes",
    feat_3_desc:
      "Observa Pokémon salvajes moverse por rutas y aguas antes de combatir, entra en arenas de combate 3D creadas desde el entorno actual y recorre Hoenn con hasta 419 acompañantes tras de ti.",
    feat_3_c1: "Arenas 3D",
    feat_3_c2: "Salvajes Libres",
    feat_3_c3: "419 Acompañantes",
    feat_qol_tag: "DÍA Y NOCHE · EXTRAS",
    feat_qol_title: "Ciclo Día/Noche, Clima y Extras",
    feat_qol_desc:
      "Vive Hoenn del amanecer a la noche con encuentros por horario y sonido ambiental de lluvia, viento, cuevas y grillos, además de división físico/especial, MTs infinitas, avance rápido, IV/EV y modo Nuzlocke.",
    feat_qol_c1: "Sonido Ambiental",
    feat_qol_c2: "Físico / Especial",
    feat_qol_c3: "Nuzlocke y 3 Ranuras",

    gal_kicker: "POSTALES DE HOENN",
    gal_title: "Descubre Hoenn en Movimiento",
    gal_desc:
      "Capturas del juego comparando los modos HD-2D, Voxel 3D y 2D Clásico junto a rutas bajo la lluvia, Pokémon salvajes y los nuevos menús táctiles.",
    gal_filter_all: "Todas (11)",
    gal_filter_modes: "Modos Visuales (3)",
    gal_filter_world: "Mundo 3D (3)",
    gal_filter_ui: "Interfaz Táctil (5)",
    gal_cap_1: "HD-2D · Ciudad Férrica al Sol",
    gal_cap_2: "Voxel 3D · Ciudad Férrica",
    gal_cap_3: "2D Clásico · Vista Panorámica",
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
      "Pokémon y Pokémon Edición Esmeralda son marcas registradas y © de Nintendo, Creatures Inc. y GAME FREAK inc. Proyecto fan no comercial sin afiliación ni respaldo de los titulares. No se alojan ni distribuyen ROMs, gráficos extraídos, audio ni archivos VPK precompilados. Usa este generador únicamente con una copia de seguridad volcada legalmente de tu propio cartucho original; este proyecto no promueve ni facilita la piratería, no ofrece enlaces a ROMs y el VPK generado no debe compartirse ni redistribuirse. Capa multiplataforma/Vita bajo licencia MIT; código derivado de Emerald 3DS bajo licencia CC BY-NC-SA 4.0."
  }
});

export function detectInitialLang() {
  try {
    const queryLang = new URLSearchParams(window.location.search).get("lang");
    if (queryLang && SUPPORTED_LANGS.includes(queryLang)) {
      return queryLang;
    }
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
    const revision = kind === "full" ? "?v=compact" : "";
    const webpEls = document.querySelectorAll(`[data-logo-source="${kind}-webp"]`);
    for (const el of webpEls) {
      el.setAttribute("srcset", `assets/web/logos/logo-${kind}-${safeLang}.webp${revision}`);
    }
    const imgEls = document.querySelectorAll(`[data-logo-img="${kind}"]`);
    for (const img of imgEls) {
      img.setAttribute("src", `assets/web/logos/logo-${kind}-${safeLang}.png${revision}`);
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
