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
  dex: true,
  hoenn: true,
  guides: true,
  changes: true
});

// Tiny label lookup so event/mechanic views link to #/dex/:id without eager pokedex.json fetch.
const QUICK_SPECIES_NAMES = Object.freeze({
  151: "Mew",
  249: "Lugia",
  250: "Ho-Oh",
  251: "Celebi",
  337: "Lunatone",
  338: "Solrock",
  380: "Latias",
  381: "Latios",
  385: "Jirachi",
  386: "Deoxys"
});

const STRINGS = Object.freeze({
  en: {
    site_title: "Emerald Vita Wiki — Player Guide & Reference",
    header_badge: "WIKI · v0.7",
    skip_to_content: "Skip to content",
    nav_home: "Overview",
    nav_events: "Events",
    nav_dex: "National Dex",
    nav_mechanics: "Mechanics",
    nav_hoenn: "Hoenn",
    nav_guides: "Install",
    nav_changes: "Changes",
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
    home_lead: "Bilingual reference for Pokémon Emerald Vita v0.7: postgame legendary events, all 386 Pokédex entries, Hoenn wild encounter tables, and Vita options.",
    home_search_label: "Search Pokédex, Hoenn areas, events, and mechanics",
    home_search_placeholder: "Try #385 Jirachi, Route 114, Ledyba, Meteor Falls, Timed Encounters…",
    home_search_clear: "Clear",
    home_search_loading: "Searching Pokédex and Hoenn tables…",
    home_search_empty: "No matching Pokédex entry, area, event, or mechanic was found.",
    home_events_title: "Postgame Events (6 Guides · 7 Catches)",
    home_events_desc: "Spoiler-free hints followed by expandable step-by-step solutions for Jirachi, Celebi, Deoxys, Mew, Lugia, Ho-Oh, and Southern Island Latias/Latios.",
    home_events_cta: "Browse all 6 event guides →",
    home_dex_title: "National Pokédex (386 Species)",
    home_dex_desc: "Base stats, abilities, exact Gen 3 + Lv. 40 trade evolutions, event links, and habitats (includes a 202-species Hoenn regional filter).",
    home_dex_cta: "Open National Pokédex →",
    home_hoenn_title: "Hoenn Area & Route Tables (64 Zones)",
    home_hoenn_desc: "Explore by route, town, cave, or dive area: grass, surf, rock smash, rod tiers, Feebas/Mirage specials, DexNav groups, and timed slots.",
    home_hoenn_cta: "Explore Hoenn areas →",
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
    event_species_links: "Pokédex entries",
    event_partner_links: "Required party Pokémon",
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
    dex_title: "National Pokédex (386 Species)",
    dex_lead: "All 386 species parsed directly from Emerald Vita v0.7 source data, with a toggleable 202-species Hoenn regional filter and cross-links to areas and events.",
    dex_search_label: "Search by # / name / type / ability / area",
    dex_search_placeholder: "e.g. 385, Jirachi, Steel, Route 114, Nidoran F…",
    dex_filter_scope: "Pokédex",
    dex_scope_all: "National (386)",
    dex_scope_hoenn: "Hoenn (202)",
    dex_filter_type: "Type",
    dex_all_types: "All types",
    dex_filter_area: "Hoenn Area",
    dex_all_areas: "All areas",
    dex_filter_method: "Encounter / Source",
    dex_all_methods: "All methods",
    dex_method_events: "Postgame event guides",
    dex_method_none: "No wild encounter listed",
    dex_filter_time: "Time phase",
    dex_all_times: "Any time",
    dex_reset_filters: "Reset filters",
    dex_showing: "Showing {shown} of {total} species",
    dex_empty: "No species match the active search and filters.",
    dex_national_tag: "National #{id}",
    dex_hoenn_tag: "Hoenn #{id}",
    dex_hoenn_none: "National only (not in Hoenn 202)",
    dex_no_wild_short: "No wild encounter listed",
    dex_no_wild_detail: "No wild encounter listed in Emerald Vita encounter tables. Check evolution lines, fossils, breeding, gifts, or event guides below.",
    dex_events_tag: "Event: {names}",
    dex_areas_count: "{count} area entries",
    dex_specs_title: "Species profile",
    dex_abilities: "Abilities",
    dex_catch_rate: "Catch rate",
    dex_gender: "Gender ratio",
    dex_gender_none: "Genderless",
    dex_gender_male: "100% Male",
    dex_gender_female: "100% Female",
    dex_gender_split: "{male}% Male / {female}% Female",
    dex_stats_title: "Base stats",
    dex_stat_hp: "HP",
    dex_stat_atk: "Atk",
    dex_stat_def: "Def",
    dex_stat_spa: "Sp. Atk",
    dex_stat_spd: "Sp. Def",
    dex_stat_spe: "Speed",
    dex_stat_bst: "Total BST",
    dex_evo_title: "Evolution family & conditions",
    dex_evo_from: "Evolves from",
    dex_evo_to: "Evolves into",
    dex_evo_single: "This species has no pre-evolutions or evolutions in Gen 3.",
    dex_wild_title: "Hoenn wild encounters",
    dex_wild_timed_note: "Some land slots change with Options > World > Timed Encounters (ON by default).",
    dex_col_area: "Area",
    dex_col_subarea: "Zone / Floor",
    dex_col_method: "Method",
    dex_col_levels: "Levels",
    dex_col_rates: "Appearance rate",
    dex_events_title: "Events & story links",
    dex_event_catch_label: "Postgame event catch",
    dex_event_partner_label: "Key party requirement for event",
    dex_prev: "Previous",
    dex_next: "Next",
    dex_all_btn: "All Pokédex",
    hoenn_title: "Hoenn Areas & Encounter Tables",
    hoenn_lead: "64 encounter areas resolved from map headers, wild tables, Region Map DexNav groupings, and Timed Encounters.",
    hoenn_search_label: "Search area name or Pokémon found there",
    hoenn_search_placeholder: "e.g. Route 114, Meteor Falls, Relicanth, Zangoose…",
    hoenn_filter_cat: "Area type",
    hoenn_cat_all: "All areas (64)",
    hoenn_cat_route: "Routes",
    hoenn_cat_town: "Towns & Cities",
    hoenn_cat_dungeon: "Caves & Landmarks",
    hoenn_cat_underwater: "Underwater",
    hoenn_filter_timed: "Timed Encounters only",
    hoenn_showing: "Showing {shown} of {total} areas",
    hoenn_empty: "No Hoenn areas match that search or filter.",
    hoenn_timed_badge: "Timed Land Slots",
    hoenn_species_count: "{count} species",
    hoenn_dexnav_group: "Region Map / DexNav group:",
    hoenn_linked_special: "Connected special areas in this DexNav group:",
    hoenn_related_events: "Related postgame event guides:",
    hoenn_species_index: "Species appearing here",
    hoenn_encounters_title: "Encounter tables",
    hoenn_phase_label: "Clock phase preview (Land encounters):",
    hoenn_phase_compare: "Compare all phases",
    hoenn_phase_morning: "Morning (07:00–11:59)",
    hoenn_phase_day: "Day (12:00–20:59)",
    hoenn_phase_night: "Night (21:00–06:59)",
    hoenn_phase_base: "Timed OFF (Base)",
    hoenn_same_all_hours: "Unchanged by Timed Encounters (same at all hours).",
    hoenn_col_species: "Pokémon",
    hoenn_col_levels: "Lv.",
    hoenn_col_rate: "Rate",
    hoenn_col_base: "Base (OFF)",
    hoenn_col_morning: "Morning",
    hoenn_col_day: "Day",
    hoenn_col_night: "Night",
    hoenn_note_mirage: "Special zone rule: This land grass table only spawns when Mirage Island appears on Route 130.",
    hoenn_note_feebas: "Special Trend fishing rule (src/wild_encounter.c): 50% catch rate with any rod, only on 6 Dewford-Trend-seeded water tiles on Route 119.",
    hoenn_note_altering_default: "Default Altering Cave encounter table (VAR_ALTERING_CAVE_WILD_SET = 0).",
    hoenn_note_altering_gift: "Mystery Gift Altering Cave table (only active if VAR_ALTERING_CAVE_WILD_SET is switched via Mystery Gift).",
    hoenn_special_tag_mirage: "Mirage Island only",
    hoenn_special_tag_feebas: "6 Trend-seeded tiles",
    hoenn_special_tag_gift: "Mystery Gift table",
    hoenn_all_btn: "All Hoenn areas",
    method_land: "Grass / Cave",
    method_water: "Surf",
    method_rock: "Rock Smash",
    method_fishing: "Fishing",
    rod_old_rod: "Old Rod",
    rod_good_rod: "Good Rod",
    rod_super_rod: "Super Rod",
    phase_all: "All hours",
    phase_base: "Timed OFF",
    phase_morning: "Morning",
    phase_day: "Day",
    phase_night: "Night",
    evo_level: "Level {param}",
    evo_friendship: "Level up with high Friendship (≥ {threshold})",
    evo_friendship_day: "High Friendship (≥ {threshold}) during {hours} (in-game RTC)",
    evo_friendship_night: "High Friendship (≥ {threshold}) during {hours} (in-game RTC)",
    evo_item: "Use {item}",
    evo_trade: "Trade · or reach Lv. {vitaLevel} (Trade Evo option, ON by default)",
    evo_trade_item: "Trade holding {item} · or reach Lv. {vitaLevel} holding {item} (item consumed)",
    evo_level_atk_gt_def: "Level {param} with Attack > Defense",
    evo_level_atk_lt_def: "Level {param} with Attack < Defense",
    evo_level_atk_eq_def: "Level {param} with Attack = Defense",
    evo_level_silcoon: "Level {param} (personality value ≤ 4 -> Silcoon branch)",
    evo_level_cascoon: "Level {param} (personality value > 4 -> Cascoon branch)",
    evo_level_ninjask: "Level {param}",
    evo_level_shedinja: "Level {param} with an empty party slot and a Poké Ball in the Bag",
    evo_beauty: "Level up with Beauty ≥ {param}",
    home_guides_title: "Installation, Saves & Troubleshooting",
    home_guides_desc: "Clean ROM requirements (BPEE/BPES/BPEF/BPEI + PT-BR), VitaShell & libshacccg setup, ux0:data/POKEVITA/ backups, and Vita controls.",
    home_guides_cta: "Read install & troubleshooting →",
    home_changes_title: "v0.7 Release Notes & Credits",
    home_changes_desc: "What shipped in Emerald Vita v0.7, known hardware caveats, and Emerald 3DS (CC BY-NC-SA 4.0) attributions.",
    home_changes_cta: "View v0.7 changes & credits →",
    guides_title: "Installation, Saves & Troubleshooting",
    guides_lead: "Verified setup steps for Web VPK Builder, source compilation, PS Vita installation, ux0:data/POKEVITA/ save backups, and controls.",
    guides_release_cta: "GitHub v0.7 Release Notes",
    guides_rom_code: "Code",
    guides_rom_lang: "Region / Language",
    guides_rom_sha1: "Expected SHA-1",
    guides_col_button: "PS Vita Button",
    guides_col_action: "Action",
    changes_title: "Emerald Vita v0.7 Changes & Credits",
    changes_lead: "Summary of v0.7 additions against game build 073b46a3 and site commit 31650eaa, hardware caveats, and upstream attributions.",
    changes_highlights_title: "What changed in v0.7",
    changes_caveats_title: "Known caveats & hardware status",
    changes_credits_title: "Credits & Licenses",
    changes_col_contributor: "Author / Upstream",
    changes_col_scope: "Contribution",
    changes_col_license: "License",
    footer_legal: "Pokémon and Pokémon Emerald are trademarks and © of Nintendo, Creatures Inc., and GAME FREAK inc. Unofficial non-commercial fan port; no ROMs, extracted game graphics, audio, or VPKs are hosted here. Multiplatform/Vita layer licensed under MIT; code derived from Emerald 3DS licensed under CC BY-NC-SA 4.0."
  },
  es: {
    site_title: "Wiki de Esmeralda Vita — Guía del Jugador y Referencia",
    header_badge: "WIKI · v0.7",
    skip_to_content: "Ir al contenido",
    nav_home: "Inicio",
    nav_events: "Eventos",
    nav_dex: "Nacional",
    nav_mechanics: "Mecánicas",
    nav_hoenn: "Hoenn",
    nav_guides: "Instalación",
    nav_changes: "Cambios",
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
    home_lead: "Referencia bilingüe para Pokémon Esmeralda Vita v0.7: eventos legendarios postliga, Pokédex completa de 386 especies, zonas de Hoenn y opciones de Vita.",
    home_search_label: "Buscar en Pokédex, zonas de Hoenn, eventos y mecánicas",
    home_search_placeholder: "Prueba #385 Jirachi, Ruta 114, Ledyba, Cascada Meteoro, Encuentros por hora…",
    home_search_clear: "Limpiar",
    home_search_loading: "Buscando en Pokédex y tablas de Hoenn…",
    home_search_empty: "No se encontró ningún Pokémon, zona, evento ni mecánica para esa búsqueda.",
    home_events_title: "Eventos Postliga (6 Guías · 7 Capturas)",
    home_events_desc: "Pistas sin destripes seguidas de soluciones paso a paso desplegables para Jirachi, Celebi, Deoxys, Mew, Lugia, Ho-Oh y Latias/Latios en Isla del Sur.",
    home_events_cta: "Ver las 6 guías de eventos →",
    home_dex_title: "Pokédex Nacional (386 Especies)",
    home_dex_desc: "Estadísticas base, habilidades, evoluciones de 3.ª gen + Nv. 40 por intercambio y hábitats (incluye filtro regional para los 202 de Hoenn).",
    home_dex_cta: "Abrir Pokédex Nacional →",
    home_hoenn_title: "Zonas y Rutas de Hoenn (64 Zonas)",
    home_hoenn_desc: "Explora por ruta, pueblo, cueva o inmersión: hierba, surf, golpe roca, cañas, reglas de Feebas/Isla Espejismo, DexNav y horarios.",
    home_hoenn_cta: "Explorar zonas de Hoenn →",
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
    event_species_links: "Fichas de Pokédex",
    event_partner_links: "Pokémon necesarios en el equipo",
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
    dex_title: "Pokédex Nacional (386 Especies)",
    dex_lead: "Las 386 especies extraídas directamente de los archivos de Esmeralda Vita v0.7, con filtro regional de Hoenn (202) y enlaces a zonas y eventos.",
    dex_search_label: "Buscar por # / nombre / tipo / habilidad / zona",
    dex_search_placeholder: "Ej.: 385, Jirachi, Acero, Ruta 114, Nidoran F…",
    dex_filter_scope: "Pokédex",
    dex_scope_all: "Nacional (386)",
    dex_scope_hoenn: "Hoenn (202)",
    dex_filter_type: "Tipo",
    dex_all_types: "Todos los tipos",
    dex_filter_area: "Zona de Hoenn",
    dex_all_areas: "Todas las zonas",
    dex_filter_method: "Encuentro / Fuente",
    dex_all_methods: "Todos los métodos",
    dex_method_events: "Guías de eventos postliga",
    dex_method_none: "Sin encuentro salvaje registrado",
    dex_filter_time: "Franja horaria",
    dex_all_times: "Cualquier hora",
    dex_reset_filters: "Limpiar filtros",
    dex_showing: "Mostrando {shown} de {total} especies",
    dex_empty: "Ninguna especie coincide con la búsqueda y los filtros activos.",
    dex_national_tag: "Nacional #{id}",
    dex_hoenn_tag: "Hoenn #{id}",
    dex_hoenn_none: "Solo Nacional (fuera de Hoenn 202)",
    dex_no_wild_short: "Sin encuentro salvaje registrado",
    dex_no_wild_detail: "Sin encuentro salvaje registrado en las tablas de Esmeralda Vita. Comprueba evoluciones, fósiles, crianza, regalos o guías de evento.",
    dex_events_tag: "Evento: {names}",
    dex_areas_count: "{count} registros de zona",
    dex_specs_title: "Perfil de especie",
    dex_abilities: "Habilidades",
    dex_catch_rate: "Ratio de captura",
    dex_gender: "Proporción de sexo",
    dex_gender_none: "Sin género",
    dex_gender_male: "100 % Macho",
    dex_gender_female: "100 % Hembra",
    dex_gender_split: "{male} % Macho / {female} % Hembra",
    dex_stats_title: "Estadísticas base",
    dex_stat_hp: "PS",
    dex_stat_atk: "Ataque",
    dex_stat_def: "Defensa",
    dex_stat_spa: "At. Esp.",
    dex_stat_spd: "Def. Esp.",
    dex_stat_spe: "Velocidad",
    dex_stat_bst: "Total base",
    dex_evo_title: "Línea evolutiva y condiciones",
    dex_evo_from: "Evoluciona de",
    dex_evo_to: "Evoluciona a",
    dex_evo_single: "Esta especie no tiene preevoluciones ni evoluciones en 3.ª gen.",
    dex_wild_title: "Encuentros salvajes en Hoenn",
    dex_wild_timed_note: "Algunas ranuras de tierra cambian con Opciones > Mundo > Encuentros por hora (SÍ por defecto).",
    dex_col_area: "Zona",
    dex_col_subarea: "Subzona / Planta",
    dex_col_method: "Método",
    dex_col_levels: "Niveles",
    dex_col_rates: "Probabilidad",
    dex_events_title: "Eventos y enlaces de historia",
    dex_event_catch_label: "Captura de evento postliga",
    dex_event_partner_label: "Requisito clave del equipo en evento",
    dex_prev: "Anterior",
    dex_next: "Siguiente",
    dex_all_btn: "Toda la Pokédex",
    hoenn_title: "Zonas de Hoenn y Encuentros",
    hoenn_lead: "64 zonas con encuentros resueltas desde cabeceras de mapa, tablas salvajes, agrupación DexNav del mapa regional y Encuentros por hora.",
    hoenn_search_label: "Buscar zona o Pokémon que aparece en ella",
    hoenn_search_placeholder: "Ej.: Ruta 114, Cascada Meteoro, Relicanth, Zangoose…",
    hoenn_filter_cat: "Tipo de zona",
    hoenn_cat_all: "Todas las zonas (64)",
    hoenn_cat_route: "Rutas",
    hoenn_cat_town: "Pueblos y ciudades",
    hoenn_cat_dungeon: "Cuevas y lugares",
    hoenn_cat_underwater: "Bajo el agua",
    hoenn_filter_timed: "Solo con encuentros por hora",
    hoenn_showing: "Mostrando {shown} de {total} zonas",
    hoenn_empty: "Ninguna zona de Hoenn coincide con la búsqueda o filtro.",
    hoenn_timed_badge: "Por hora en hierba",
    hoenn_species_count: "{count} especies",
    hoenn_dexnav_group: "Grupo en Mapa / DexNav:",
    hoenn_linked_special: "Subzonas especiales conectadas en este grupo DexNav:",
    hoenn_related_events: "Guías de evento postliga relacionadas:",
    hoenn_species_index: "Especies presentes aquí",
    hoenn_encounters_title: "Tablas de encuentro",
    hoenn_phase_label: "Vista previa horaria (Hierba y cuevas):",
    hoenn_phase_compare: "Comparar franjas",
    hoenn_phase_morning: "Mañana (07:00–11:59)",
    hoenn_phase_day: "Día (12:00–20:59)",
    hoenn_phase_night: "Noche (21:00–06:59)",
    hoenn_phase_base: "Desactivado (Base)",
    hoenn_same_all_hours: "Sin cambios por horario (igual todo el día).",
    hoenn_col_species: "Pokémon",
    hoenn_col_levels: "Nv.",
    hoenn_col_rate: "Prob.",
    hoenn_col_base: "Base (OFF)",
    hoenn_col_morning: "Mañana",
    hoenn_col_day: "Día",
    hoenn_col_night: "Noche",
    hoenn_note_mirage: "Regla especial: Esta tabla de hierba solo aparece cuando Isla Espejismo está activa en Ruta 130.",
    hoenn_note_feebas: "Regla especial de pesca (src/wild_encounter.c): 50 % con cualquier caña, solo en las 6 casillas de agua fijadas por la moda de Azuliza en Ruta 119.",
    hoenn_note_altering_default: "Tabla por defecto de Cueva Cambiante (VAR_ALTERING_CAVE_WILD_SET = 0).",
    hoenn_note_altering_gift: "Tabla de Regalo Misterioso de Cueva Cambiante (solo activa si se cambia VAR_ALTERING_CAVE_WILD_SET).",
    hoenn_special_tag_mirage: "Solo Isla Espejismo",
    hoenn_special_tag_feebas: "6 casillas por moda",
    hoenn_special_tag_gift: "Regalo Misterioso",
    hoenn_all_btn: "Todas las zonas de Hoenn",
    method_land: "Hierba / Cueva",
    method_water: "Surf",
    method_rock: "Golpe Roca",
    method_fishing: "Pesca",
    rod_old_rod: "Caña Vieja",
    rod_good_rod: "Caña Buena",
    rod_super_rod: "Supercaña",
    phase_all: "Todo el día",
    phase_base: "Sin horario",
    phase_morning: "Mañana",
    phase_day: "Día",
    phase_night: "Noche",
    evo_level: "Nivel {param}",
    evo_friendship: "Subir nivel con Amistad alta (≥ {threshold})",
    evo_friendship_day: "Amistad alta (≥ {threshold}) de {hours} (reloj RTC del juego)",
    evo_friendship_night: "Amistad alta (≥ {threshold}) de {hours} (reloj RTC del juego)",
    evo_item: "Usar {item}",
    evo_trade: "Intercambio · o alcanzar Nv. {vitaLevel} (opción Trade Evo, SÍ por defecto)",
    evo_trade_item: "Intercambio con {item} · o Nv. {vitaLevel} llevando {item} (consume el objeto)",
    evo_level_atk_gt_def: "Nivel {param} con Ataque > Defensa",
    evo_level_atk_lt_def: "Nivel {param} con Ataque < Defensa",
    evo_level_atk_eq_def: "Nivel {param} con Ataque = Defensa",
    evo_level_silcoon: "Nivel {param} (personalidad ≤ 4 -> rama Silcoon)",
    evo_level_cascoon: "Nivel {param} (personalidad > 4 -> rama Cascoon)",
    evo_level_ninjask: "Nivel {param}",
    evo_level_shedinja: "Nivel {param} con un hueco libre en el equipo y una Poké Ball en la mochila",
    evo_beauty: "Subir nivel con Belleza ≥ {param}",
    home_guides_title: "Instalación, Partidas y Problemas",
    home_guides_desc: "Requisitos de ROM limpia (BPEE/BPES/BPEF/BPEI + PT-BR), VitaShell y libshacccg, copias de ux0:data/POKEVITA/ y controles.",
    home_guides_cta: "Ver guía de instalación y ayuda →",
    home_changes_title: "Notas de la v0.7 y Créditos",
    home_changes_desc: "Novedades de Esmeralda Vita v0.7, avisos de estado en consola real y atribuciones de Emerald 3DS (CC BY-NC-SA 4.0).",
    home_changes_cta: "Ver cambios de la v0.7 y créditos →",
    guides_title: "Instalación, Partidas y Problemas",
    guides_lead: "Pasos verificados para el Generador Web de VPK, compilación local, instalación en PS Vita, respaldo de ux0:data/POKEVITA/ y controles.",
    guides_release_cta: "Notas de lanzamiento v0.7 en GitHub",
    guides_rom_code: "Código",
    guides_rom_lang: "Región / Idioma",
    guides_rom_sha1: "SHA-1 esperado",
    guides_col_button: "Botón de PS Vita",
    guides_col_action: "Acción",
    changes_title: "Novedades de Esmeralda Vita v0.7 y Créditos",
    changes_lead: "Resumen de cambios de la versión v0.7 (compilación 073b46a3 · sitio 31650eaa), limitaciones conocidas y créditos.",
    changes_highlights_title: "Qué cambió en la v0.7",
    changes_caveats_title: "Avisos importantes y estado en consola",
    changes_credits_title: "Créditos y licencias",
    changes_col_contributor: "Autor / Proyecto base",
    changes_col_scope: "Aportación",
    changes_col_license: "Licencia",
    footer_legal: "Pokémon y Pokémon Edición Esmeralda son marcas registradas y © de Nintendo, Creatures Inc. y GAME FREAK inc. Proyecto fan no comercial; aquí no se alojan ROMs, gráficos extraídos, audio ni VPKs. Capa multiplataforma/Vita bajo licencia MIT; código derivado de Emerald 3DS bajo licencia CC BY-NC-SA 4.0."
  }
});

const dataCache = new Map();
const memoryChecklist = new Set();

const state = {
  lang: "en",
  searchQuery: "",
  dex: {
    query: "",
    scope: "all",
    type: "all",
    area: "all",
    method: "all",
    time: "all"
  },
  hoenn: {
    query: "",
    category: "all",
    timedOnly: false,
    phase: "all"
  },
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
  if (parts[0] === "dex" && parts.length === 1) {
    return { page: "dex", raw };
  }
  if (parts[0] === "dex" && parts.length === 2) {
    return { page: "dex-detail", ref: decodeURIComponent(parts[1]), raw };
  }
  if (parts[0] === "hoenn" && parts.length === 1) {
    return { page: "hoenn", raw };
  }
  if (parts[0] === "hoenn" && parts.length === 2) {
    return { page: "hoenn-detail", slug: decodeURIComponent(parts[1]), raw };
  }
  if (parts[0] === "guides" && parts.length === 1) {
    return { page: "guides", raw };
  }
  if (parts[0] === "changes" && parts.length === 1) {
    return { page: "changes", raw };
  }
  return { page: "not-found", raw };
}

function getNavItems() {
  const items = [
    { id: "home", href: "#/", labelKey: "nav_home" },
    { id: "events", href: "#/events", labelKey: "nav_events" },
    { id: "dex", href: "#/dex", labelKey: "nav_dex" },
    { id: "mechanics", href: "#/mechanics", labelKey: "nav_mechanics" },
    { id: "hoenn", href: "#/hoenn", labelKey: "nav_hoenn" },
    { id: "guides", href: "#/guides", labelKey: "nav_guides" },
    { id: "changes", href: "#/changes", labelKey: "nav_changes" }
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
      (item.id === "dex" && (activePage === "dex" || activePage === "dex-detail")) ||
      (item.id === "hoenn" && (activePage === "hoenn" || activePage === "hoenn-detail")) ||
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

function padDex(num) {
  return String(num).padStart(3, "0");
}

function makeTypeBadge(typeId, typesDict) {
  const label = typesDict && typesDict[typeId] ? loc(typesDict[typeId]) : typeId;
  return el("span", { class: `wiki-type-badge wiki-type-${typeId}` }, label);
}

function formatEvoCondition(edge, itemsDict) {
  const vars = {
    param: edge.param,
    threshold: edge.threshold,
    hours: edge.hours,
    vitaLevel: edge.vitaLevel,
    item: edge.item && itemsDict && itemsDict[edge.item] ? loc(itemsDict[edge.item]) : (edge.item || "")
  };
  return t(`evo_${edge.method}`, vars);
}

function formatGenderText(gender) {
  if (!gender || gender.kind === "genderless") {
    return t("dex_gender_none");
  }
  if (gender.kind === "male_only") {
    return t("dex_gender_male");
  }
  if (gender.kind === "female_only") {
    return t("dex_gender_female");
  }
  const f = gender.femalePct;
  const m = Number((100 - f).toFixed(1));
  return t("dex_gender_split", { male: m, female: f });
}

function formatLevelRange(minLvl, maxLvl) {
  return minLvl === maxLvl ? `Lv. ${minLvl}` : `Lv. ${minLvl}–${maxLvl}`;
}

function formatMethodLabel(method, rod) {
  if (method === "fishing" && rod) {
    return `${t("method_fishing")} (${t(`rod_${rod}`)})`;
  }
  return t(`method_${method}`);
}

function areaHasTimedModified(area) {
  return area.submaps.some((sub) => sub.encounters.land && sub.encounters.land.timedModified);
}

function getSpecialTagForWild(special) {
  if (special === "mirage_island") {
    return t("hoenn_special_tag_mirage");
  }
  if (special === "feebas_tiles") {
    return t("hoenn_special_tag_feebas");
  }
  if (special === "altering_cave_gift") {
    return t("hoenn_special_tag_gift");
  }
  return null;
}

function makeCaptureFigure(capture) {
  if (!capture || !capture.base) {
    return null;
  }
  return el("figure", { class: "wiki-capture-figure" }, [
    el("picture", null, [
      el("source", { srcset: `../assets/web/captures/${capture.base}.webp`, type: "image/webp" }),
      el("img", {
        src: `../assets/web/captures/${capture.base}.jpg`,
        alt: loc(capture.alt),
        width: "960",
        height: "544",
        loading: "lazy",
        decoding: "async"
      })
    ]),
    capture.caption ? el("figcaption", null, loc(capture.caption)) : null
  ]);
}

function buildSearchCorpus(
  eventsData,
  mechanicsData,
  pokedexData = null,
  hoennData = null,
  guidesData = null,
  changesData = null
) {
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
      href: "#/mechanics",
      scrollId: `sec-${sec.id}`,
      meta: `${t("nav_mechanics")} · ${loc(sec.optionPath)}`,
      title: loc(sec.title),
      desc: loc(sec.summary),
      norm: normalizeText(haystack)
    });
  }
  if (hoennData) {
    for (const area of hoennData.areas) {
      const subLabels = area.submaps.map((sub) => `${sub.name.en} ${sub.name.es}`).join(" ");
      const haystack = `${area.slug} ${area.name.en} ${area.name.es} ${subLabels}`;
      entries.push({
        href: `#/hoenn/${area.slug}`,
        meta: `${t("nav_hoenn")} · ${t(`hoenn_cat_${area.category}`)}`,
        title: loc(area.name),
        desc: `${t("hoenn_species_count", { count: area.speciesIds.length })}${areaHasTimedModified(area) ? ` · ${t("hoenn_timed_badge")}` : ""}`,
        norm: normalizeText(haystack)
      });
    }
  }
  if (pokedexData) {
    for (const sp of pokedexData.species) {
      const typeNames = sp.types.map((tid) => `${pokedexData.types[tid].en} ${pokedexData.types[tid].es}`).join(" ");
      const abNames = sp.abilities.map((aid) => `${pokedexData.abilities[aid].en} ${pokedexData.abilities[aid].es}`).join(" ");
      const aliasStr = (sp.aliases || []).join(" ");
      const haystack = `${sp.id} #${sp.id} ${padDex(sp.id)} #${padDex(sp.id)} ${sp.slug} ${sp.name.en} ${sp.name.es} ${aliasStr} ${typeNames} ${abNames}`;
      const tags = sp.types.map((tid) => loc(pokedexData.types[tid])).join(" / ");
      entries.push({
        href: `#/dex/${sp.id}`,
        meta: `#${padDex(sp.id)} · ${tags}`,
        title: `#${padDex(sp.id)} ${loc(sp.name)}`,
        desc: sp.events.length > 0
          ? t("dex_events_tag", { names: sp.events.join(", ") })
          : (sp.wild.length > 0 ? t("dex_areas_count", { count: sp.wild.length }) : t("dex_no_wild_short")),
        norm: normalizeText(haystack)
      });
    }
  }
  if (guidesData) {
    for (const sec of guidesData.sections) {
      const faqText = (sec.faq || []).map((f) => `${loc(f.q)} ${loc(f.a)}`).join(" ");
      const romText = (sec.roms || []).map((r) => `${r.code} ${loc(r.lang)}`).join(" ");
      const ctrlText = (sec.controls || []).map((c) => `${loc(c.btn)} ${loc(c.act)}`).join(" ");
      const haystack = [
        sec.id,
        loc(sec.title),
        loc(sec.summary),
        ...(sec.steps ? loc(sec.steps) : []),
        ...(sec.items ? loc(sec.items) : []),
        faqText,
        romText,
        ctrlText
      ].join(" ");
      entries.push({
        href: "#/guides",
        scrollId: `sec-guide-${sec.id}`,
        meta: `${t("nav_guides")} · ${loc(sec.kicker)}`,
        title: loc(sec.title),
        desc: loc(sec.summary),
        norm: normalizeText(haystack)
      });
    }
  }
  if (changesData) {
    for (const hl of changesData.highlights) {
      const haystack = `${changesData.baseline.version} ${hl.id} ${hl.tag} ${loc(hl.title)} ${loc(hl.bullets).join(" ")}`;
      entries.push({
        href: "#/changes",
        scrollId: `sec-${hl.id}`,
        meta: `${t("nav_changes")} · ${hl.tag}`,
        title: loc(hl.title),
        desc: loc(hl.bullets)[0],
        norm: normalizeText(haystack)
      });
    }
    const creditsText = changesData.credits.map((c) => `${c.name} ${loc(c.role)} ${c.license}`).join(" ");
    entries.push({
      href: "#/changes",
      scrollId: "sec-credits",
      meta: `${t("nav_changes")} · ${changesData.baseline.version}`,
      title: t("changes_credits_title"),
      desc: `${changesData.credits.map((c) => c.name).slice(0, 3).join(", ")}…`,
      norm: normalizeText(`${changesData.baseline.version} ${t("changes_credits_title")} ${creditsText}`)
    });
    const caveatsText = loc(changesData.caveats).join(" ");
    entries.push({
      href: "#/changes",
      scrollId: "sec-caveats",
      meta: `${t("nav_changes")} · ${changesData.baseline.version}`,
      title: t("changes_caveats_title"),
      desc: loc(changesData.caveats)[0],
      norm: normalizeText(`${changesData.baseline.version} ${t("changes_caveats_title")} ${caveatsText}`)
    });
  }
  return entries;
}

function renderSearchResults(container, corpus, query, pendingExtra = false) {
  clearNode(container);
  const needle = normalizeText(query);
  if (!needle) {
    return;
  }
  const tokens = needle.split(/\s+/).filter(Boolean);
  const hits = corpus.filter((item) => tokens.every((tok) => item.norm.includes(tok)));
  if (pendingExtra) {
    container.appendChild(el("p", { class: "wiki-muted-note" }, t("home_search_loading")));
  }
  if (hits.length === 0) {
    if (!pendingExtra) {
      container.appendChild(el("p", { class: "wiki-p" }, t("home_search_empty")));
    }
    return;
  }
  for (const hit of hits.slice(0, 14)) {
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
  let fullCorpusPromise = null;

  const ensureFullCorpus = () => {
    if (
      dataCache.has("pokedex") &&
      dataCache.has("hoenn") &&
      dataCache.has("guides") &&
      dataCache.has("changes")
    ) {
      return Promise.resolve(
        buildSearchCorpus(
          eventsData,
          mechanicsData,
          dataCache.get("pokedex"),
          dataCache.get("hoenn"),
          dataCache.get("guides"),
          dataCache.get("changes")
        )
      );
    }
    if (!fullCorpusPromise) {
      fullCorpusPromise = Promise.all([
        fetchData("pokedex"),
        fetchData("hoenn"),
        fetchData("guides"),
        fetchData("changes")
      ]).then(([pokedexData, hoennData, guidesData, changesData]) =>
        buildSearchCorpus(eventsData, mechanicsData, pokedexData, hoennData, guidesData, changesData)
      );
    }
    return fullCorpusPromise;
  };

  const getCurrentCorpus = () =>
    buildSearchCorpus(
      eventsData,
      mechanicsData,
      dataCache.get("pokedex") || null,
      dataCache.get("hoenn") || null,
      dataCache.get("guides") || null,
      dataCache.get("changes") || null
    );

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

  const triggerHomeSearch = () => {
    const querySnapshot = state.searchQuery;
    const needsLazy = Boolean(normalizeText(querySnapshot)) && (!dataCache.has("pokedex") || !dataCache.has("hoenn"));
    renderSearchResults(searchResults, getCurrentCorpus(), querySnapshot, needsLazy);
    if (needsLazy) {
      ensureFullCorpus()
        .then((fullCorpus) => {
          if (state.searchQuery === querySnapshot) {
            renderSearchResults(searchResults, fullCorpus, querySnapshot, false);
          }
        })
        .catch(() => {
          if (state.searchQuery === querySnapshot) {
            renderSearchResults(searchResults, getCurrentCorpus(), querySnapshot, false);
          }
        });
    }
  };

  searchInput.addEventListener("input", () => {
    state.searchQuery = searchInput.value;
    triggerHomeSearch();
  });
  clearBtn.addEventListener("click", () => {
    state.searchQuery = "";
    searchInput.value = "";
    renderSearchResults(searchResults, getCurrentCorpus(), "");
    searchInput.focus();
  });

  if (state.searchQuery) {
    triggerHomeSearch();
  }

  const eventChips = el("div", { class: "wiki-chip-row" });
  for (const ev of eventsData.events) {
    eventChips.appendChild(el("a", { href: `#/events/${ev.id}`, class: "wiki-chip-link" }, loc(ev.title).split(" — ")[0]));
  }

  const toc = [
    { id: "sec-home-search", label: t("home_search_label") },
    { id: "sec-home-events", label: t("home_events_title") },
    { id: "sec-home-dex", label: t("home_dex_title") },
    { id: "sec-home-mechanics", label: t("home_mechanics_title") },
    { id: "sec-home-hoenn", label: t("home_hoenn_title") },
    { id: "sec-home-guides", label: t("home_guides_title") },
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
      el("div", { class: "wiki-card-grid" }, [
        el("article", { class: "wiki-card" }, [
          el("h2", { class: "wiki-card-title" }, t("home_events_title")),
          el("p", { class: "wiki-p" }, t("home_events_desc")),
          el("div", { style: "margin-top: 4px; margin-bottom: 6px;" }, eventChips),
          el("a", { href: "#/events", class: "wiki-link-inline" }, t("home_events_cta"))
        ]),
        el("article", { class: "wiki-card", id: "sec-home-dex" }, [
          el("h2", { class: "wiki-card-title" }, t("home_dex_title")),
          el("p", { class: "wiki-p" }, t("home_dex_desc")),
          el("div", { class: "wiki-chip-row" }, [
            el("a", { href: "#/dex/385", class: "wiki-chip-link" }, "#385 Jirachi"),
            el("a", { href: "#/dex/386", class: "wiki-chip-link" }, "#386 Deoxys")
          ]),
          el("a", { href: "#/dex", class: "wiki-link-inline" }, t("home_dex_cta"))
        ])
      ])
    ])
  );

  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-home-mechanics" }, [
      el("div", { class: "wiki-card-grid" }, [
        el("article", { class: "wiki-card" }, [
          el("h2", { class: "wiki-card-title" }, t("home_mechanics_title")),
          el("p", { class: "wiki-p" }, t("home_mechanics_desc")),
          el("a", { href: "#/mechanics", class: "wiki-link-inline" }, t("home_mechanics_cta"))
        ]),
        el("article", { class: "wiki-card", id: "sec-home-hoenn" }, [
          el("h2", { class: "wiki-card-title" }, t("home_hoenn_title")),
          el("p", { class: "wiki-p" }, t("home_hoenn_desc")),
          el("div", { class: "wiki-chip-row" }, [
            el("a", { href: "#/hoenn/route114", class: "wiki-chip-link" }, state.lang === "es" ? "Ruta 114" : "Route 114"),
            el("a", { href: "#/hoenn/meteor-falls", class: "wiki-chip-link" }, state.lang === "es" ? "Cascada Meteoro" : "Meteor Falls")
          ]),
          el("a", { href: "#/hoenn", class: "wiki-link-inline" }, t("home_hoenn_cta"))
        ])
      ])
    ])
  );

  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-home-guides" }, [
      el("div", { class: "wiki-card-grid" }, [
        el("article", { class: "wiki-card" }, [
          el("h2", { class: "wiki-card-title" }, t("home_guides_title")),
          el("p", { class: "wiki-p" }, t("home_guides_desc")),
          el("a", { href: "#/guides", class: "wiki-link-inline" }, t("home_guides_cta"))
        ]),
        el("article", { class: "wiki-card" }, [
          el("h2", { class: "wiki-card-title" }, t("home_changes_title")),
          el("p", { class: "wiki-p" }, t("home_changes_desc")),
          el("a", { href: "#/changes", class: "wiki-link-inline" }, t("home_changes_cta"))
        ])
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

  const speciesChips = el("div", { class: "wiki-chip-row", style: "margin-top: 10px;" });
  for (const sid of ev.speciesIds || []) {
    const label = QUICK_SPECIES_NAMES[sid] ? `#${padDex(sid)} ${QUICK_SPECIES_NAMES[sid]}` : `#${padDex(sid)}`;
    speciesChips.appendChild(el("a", { href: `#/dex/${sid}`, class: "wiki-chip-link" }, label));
  }
  const partnerChips = el("div", { class: "wiki-chip-row", style: "margin-top: 8px;" });
  for (const pid of ev.partySpeciesIds || []) {
    const label = QUICK_SPECIES_NAMES[pid] ? `#${padDex(pid)} ${QUICK_SPECIES_NAMES[pid]}` : `#${padDex(pid)}`;
    partnerChips.appendChild(el("a", { href: `#/dex/${pid}`, class: "wiki-chip-link" }, label));
  }

  const prereqList = el("ul", { class: "wiki-list" });
  for (const line of loc(ev.prerequisites)) {
    prereqList.appendChild(el("li", null, line));
  }
  const prereqSection = el("section", { class: "wiki-section", id: "sec-prereqs" }, [
    el("h2", { class: "wiki-h2" }, t("event_prereqs")),
    prereqList,
    ev.speciesIds && ev.speciesIds.length > 0
      ? el("div", { style: "margin-top: 14px;" }, [
          el("span", { class: "wiki-muted-note" }, `${t("event_species_links")}:`),
          speciesChips
        ])
      : null,
    ev.partySpeciesIds && ev.partySpeciesIds.length > 0
      ? el("div", { style: "margin-top: 12px;" }, [
          el("span", { class: "wiki-muted-note" }, `${t("event_partner_links")}:`),
          partnerChips
        ])
      : null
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

    if (sec.capture) {
      sectionEl.appendChild(makeCaptureFigure(sec.capture));
    }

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
        const spIds = Array.isArray(h.speciesIds) && h.speciesIds.length > 0
          ? h.speciesIds
          : (h.speciesId ? [h.speciesId] : []);
        const spCell = spIds.length > 1
          ? el("span", null, spIds.flatMap((sid, idx) => {
              const name = QUICK_SPECIES_NAMES[sid] || `#${padDex(sid)}`;
              const node = el("a", { href: `#/dex/${sid}`, class: "wiki-link-inline" }, name);
              return idx > 0 ? [" & ", node] : [node];
            }))
          : (spIds.length === 1
              ? el("a", { href: `#/dex/${spIds[0]}`, class: "wiki-link-inline" }, h.species)
              : el("strong", null, h.species));
        const areaLinks = Array.isArray(h.areaSlugs) && h.areaSlugs.length > 0
          ? el("div", { class: "wiki-chip-row", style: "margin-top: 6px;" }, h.areaSlugs.map((slug) =>
              el("a", { href: `#/hoenn/${slug}`, class: "wiki-chip-link" }, slug)
            ))
          : null;
        tbody.appendChild(
          el("tr", null, [
            el("td", null, spCell),
            el("td", null, loc(h.when)),
            el("td", null, areaLinks ? [el("span", null, loc(h.areas)), areaLinks] : loc(h.areas))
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

async function renderDexIndex() {
  const [pokedexData, hoennData] = await Promise.all([fetchData("pokedex"), fetchData("hoenn")]);
  const areaBySlug = new Map(hoennData.areas.map((a) => [a.slug, a]));

  const searchInput = el("input", {
    type: "search",
    id: "wiki-dex-search",
    class: "wiki-input",
    value: state.dex.query,
    placeholder: t("dex_search_placeholder"),
    "aria-label": t("dex_search_label")
  });

  const scopeSel = el("select", { class: "wiki-select", id: "wiki-dex-scope", "aria-label": t("dex_filter_scope") }, [
    el("option", { value: "all" }, t("dex_scope_all")),
    el("option", { value: "hoenn" }, t("dex_scope_hoenn"))
  ]);
  scopeSel.value = state.dex.scope;

  const typeSel = el("select", { class: "wiki-select", id: "wiki-dex-type", "aria-label": t("dex_filter_type") }, [
    el("option", { value: "all" }, t("dex_all_types")),
    ...Object.entries(pokedexData.types).map(([tid, names]) => el("option", { value: tid }, loc(names)))
  ]);
  typeSel.value = state.dex.type;

  const areaSel = el("select", { class: "wiki-select", id: "wiki-dex-area", "aria-label": t("dex_filter_area") }, [
    el("option", { value: "all" }, t("dex_all_areas")),
    ...hoennData.areas.map((a) => el("option", { value: a.slug }, loc(a.name)))
  ]);
  areaSel.value = state.dex.area;

  const methodSel = el("select", { class: "wiki-select", id: "wiki-dex-method", "aria-label": t("dex_filter_method") }, [
    el("option", { value: "all" }, t("dex_all_methods")),
    el("option", { value: "land" }, t("method_land")),
    el("option", { value: "water" }, t("method_water")),
    el("option", { value: "rock" }, t("method_rock")),
    el("option", { value: "fishing" }, t("method_fishing")),
    el("option", { value: "events" }, t("dex_method_events")),
    el("option", { value: "none" }, t("dex_method_none"))
  ]);
  methodSel.value = state.dex.method;

  const timeSel = el("select", { class: "wiki-select", id: "wiki-dex-time", "aria-label": t("dex_filter_time") }, [
    el("option", { value: "all" }, t("dex_all_times")),
    el("option", { value: "morning" }, t("hoenn_phase_morning")),
    el("option", { value: "day" }, t("hoenn_phase_day")),
    el("option", { value: "night" }, t("hoenn_phase_night")),
    el("option", { value: "base" }, t("hoenn_phase_base"))
  ]);
  timeSel.value = state.dex.time;

  const resetBtn = el("button", { type: "button", class: "wiki-btn-ghost" }, t("dex_reset_filters"));
  const metaCount = el("p", { class: "wiki-muted-note", "aria-live": "polite" });
  const resultsGrid = el("div", { class: "wiki-dex-grid", id: "wiki-dex-results" });

  // Precompute normalized search strings once per render so typing stays instant.
  const indexed = pokedexData.species.map((sp) => {
    const areaTokens = [];
    for (const w of sp.wild) {
      const a = areaBySlug.get(w.area);
      if (a) {
        areaTokens.push(a.name.en, a.name.es, a.slug);
      }
    }
    const text = [
      String(sp.id),
      `#${sp.id}`,
      padDex(sp.id),
      `#${padDex(sp.id)}`,
      sp.hoennId ? `hoenn ${sp.hoennId} h${sp.hoennId}` : "",
      sp.slug,
      sp.name.en,
      sp.name.es,
      ...(sp.aliases || []),
      ...sp.types.map((tid) => `${pokedexData.types[tid].en} ${pokedexData.types[tid].es}`),
      ...sp.abilities.map((aid) => `${pokedexData.abilities[aid].en} ${pokedexData.abilities[aid].es}`),
      ...areaTokens,
      ...sp.events
    ].join(" ");
    return { sp, norm: normalizeText(text) };
  });

  function wildMatchesFilters(w) {
    if (state.dex.area !== "all" && w.area !== state.dex.area) {
      return false;
    }
    if (state.dex.method !== "all" && state.dex.method !== "events" && state.dex.method !== "none" && w.method !== state.dex.method) {
      return false;
    }
    if (state.dex.time !== "all") {
      return Boolean(w.phases.all || w.phases[state.dex.time]);
    }
    return true;
  }

  function applyDexFilters() {
    const needle = normalizeText(state.dex.query);
    const tokens = needle ? needle.split(/\s+/).filter(Boolean) : [];
    const matches = [];

    for (const row of indexed) {
      const sp = row.sp;
      if (state.dex.scope === "hoenn" && sp.hoennId === null) {
        continue;
      }
      if (state.dex.type !== "all" && !sp.types.includes(state.dex.type)) {
        continue;
      }
      if (state.dex.method === "events") {
        if (sp.events.length === 0) {
          continue;
        }
      } else if (state.dex.method === "none") {
        if (sp.wild.length > 0) {
          continue;
        }
      } else if (state.dex.area !== "all" || state.dex.method !== "all" || state.dex.time !== "all") {
        if (!sp.wild.some(wildMatchesFilters)) {
          continue;
        }
      }
      if (tokens.length > 0 && !tokens.every((tok) => row.norm.includes(tok))) {
        continue;
      }
      matches.push(sp);
    }

    if (state.dex.scope === "hoenn") {
      matches.sort((a, b) => (a.hoennId || 999) - (b.hoennId || 999));
    }

    metaCount.textContent = t("dex_showing", { shown: matches.length, total: pokedexData.count });
    clearNode(resultsGrid);

    if (matches.length === 0) {
      resultsGrid.appendChild(el("p", { class: "wiki-p" }, t("dex_empty")));
      return;
    }

    const frag = document.createDocumentFragment();
    for (const sp of matches) {
      const displayNum = state.dex.scope === "hoenn" && sp.hoennId !== null
        ? `#${padDex(sp.hoennId)} (N#${padDex(sp.id)})`
        : `#${padDex(sp.id)}`;
      const uniqueAreas = new Set(sp.wild.map((w) => w.area)).size;
      let summaryText = t("dex_no_wild_short");
      if (sp.events.length > 0 && uniqueAreas === 0) {
        summaryText = t("dex_events_tag", { names: sp.events.join(", ") });
      } else if (uniqueAreas > 0) {
        summaryText = t("dex_areas_count", { count: uniqueAreas });
      }

      frag.appendChild(
        el("a", { href: `#/dex/${sp.id}`, class: "wiki-card wiki-card-link wiki-dex-card" }, [
          el("div", { class: "wiki-card-head" }, [
            el("span", { class: "wiki-dex-num" }, displayNum),
            el("span", { class: "wiki-tag" }, `BST ${sp.stats.bst}`)
          ]),
          el("h2", { class: "wiki-card-title" }, loc(sp.name)),
          el("div", { class: "wiki-chip-row" }, sp.types.map((tid) => makeTypeBadge(tid, pokedexData.types))),
          el("p", { class: "wiki-muted-note" }, summaryText)
        ])
      );
    }
    resultsGrid.appendChild(frag);
  }

  searchInput.addEventListener("input", () => {
    state.dex.query = searchInput.value;
    applyDexFilters();
  });
  scopeSel.addEventListener("change", () => {
    state.dex.scope = scopeSel.value;
    applyDexFilters();
  });
  typeSel.addEventListener("change", () => {
    state.dex.type = typeSel.value;
    applyDexFilters();
  });
  areaSel.addEventListener("change", () => {
    state.dex.area = areaSel.value;
    applyDexFilters();
  });
  methodSel.addEventListener("change", () => {
    state.dex.method = methodSel.value;
    applyDexFilters();
  });
  timeSel.addEventListener("change", () => {
    state.dex.time = timeSel.value;
    applyDexFilters();
  });
  resetBtn.addEventListener("click", () => {
    state.dex = { query: "", scope: "all", type: "all", area: "all", method: "all", time: "all" };
    searchInput.value = "";
    scopeSel.value = "all";
    typeSel.value = "all";
    areaSel.value = "all";
    methodSel.value = "all";
    timeSel.value = "all";
    applyDexFilters();
  });

  applyDexFilters();

  setContents([
    { id: "sec-dex-controls", label: t("dex_search_label") },
    { id: "sec-dex-grid", label: t("dex_title") }
  ], [
    el("a", { href: "#/hoenn", class: "wiki-link-inline" }, `${t("nav_hoenn")} →`),
    el("a", { href: "#/events", class: "wiki-link-inline" }, `${t("nav_events")} →`)
  ]);

  clearNode(els.article);
  els.article.appendChild(
    el("nav", { class: "wiki-breadcrumbs", "aria-label": "Breadcrumb" }, [
      el("a", { href: "#/" }, t("nav_home")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("span", null, t("nav_dex"))
    ])
  );
  els.article.appendChild(
    el("section", { class: "wiki-hero-block" }, [
      el("h1", { class: "wiki-h1" }, t("dex_title")),
      el("p", { class: "wiki-lead" }, t("dex_lead")),
      el("div", { class: "wiki-search-card", id: "sec-dex-controls" }, [
        el("label", { for: "wiki-dex-search", class: "wiki-search-label" }, t("dex_search_label")),
        el("div", { class: "wiki-search-row" }, [searchInput, resetBtn]),
        el("div", { class: "wiki-filter-bar" }, [
          el("label", { class: "wiki-field" }, [el("span", { class: "wiki-field-label" }, t("dex_filter_scope")), scopeSel]),
          el("label", { class: "wiki-field" }, [el("span", { class: "wiki-field-label" }, t("dex_filter_type")), typeSel]),
          el("label", { class: "wiki-field" }, [el("span", { class: "wiki-field-label" }, t("dex_filter_area")), areaSel]),
          el("label", { class: "wiki-field" }, [el("span", { class: "wiki-field-label" }, t("dex_filter_method")), methodSel]),
          el("label", { class: "wiki-field" }, [el("span", { class: "wiki-field-label" }, t("dex_filter_time")), timeSel])
        ])
      ])
    ])
  );
  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-dex-grid" }, [
      el("div", { class: "wiki-results-meta" }, metaCount),
      resultsGrid
    ])
  );
}

async function renderDexDetail(rawRef) {
  const [pokedexData, hoennData, eventsData] = await Promise.all([
    fetchData("pokedex"),
    fetchData("hoenn"),
    fetchData("events")
  ]);

  const trimmed = String(rawRef || "").trim();
  const numCandidate = Number.parseInt(trimmed, 10);
  const sp = /^\d+$/.test(trimmed)
    ? pokedexData.species.find((s) => s.id === numCandidate)
    : pokedexData.species.find((s) => s.slug === trimmed.toLowerCase());

  if (!sp) {
    renderNotFound(`#/dex/${rawRef}`);
    return;
  }

  const byId = new Map(pokedexData.species.map((s) => [s.id, s]));
  const areaBySlug = new Map(hoennData.areas.map((a) => [a.slug, a]));
  const submapById = new Map();
  for (const a of hoennData.areas) {
    for (const sub of a.submaps) {
      submapById.set(sub.id, sub);
    }
  }
  const eventById = new Map(eventsData.events.map((e) => [e.id, e]));

  const prevSp = sp.id > 1 ? byId.get(sp.id - 1) : null;
  const nextSp = sp.id < pokedexData.count ? byId.get(sp.id + 1) : null;

  const toc = [
    { id: "sec-dex-profile", label: t("dex_specs_title") },
    { id: "sec-dex-stats", label: t("dex_stats_title") },
    { id: "sec-dex-evo", label: t("dex_evo_title") },
    { id: "sec-dex-wild", label: t("dex_wild_title") }
  ];
  if (sp.events.length > 0 || (sp.eventPartners && sp.eventPartners.length > 0)) {
    toc.push({ id: "sec-dex-events", label: t("dex_events_title") });
  }

  setContents(toc, [
    el("a", { href: "#/dex", class: "wiki-link-inline" }, `← ${t("dex_all_btn")}`)
  ]);
  clearNode(els.article);

  els.article.appendChild(
    el("nav", { class: "wiki-breadcrumbs", "aria-label": "Breadcrumb" }, [
      el("a", { href: "#/" }, t("nav_home")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("a", { href: "#/dex" }, t("nav_dex")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("span", null, `#${padDex(sp.id)} ${loc(sp.name)}`)
    ])
  );

  els.article.appendChild(
    el("section", { class: "wiki-hero-block" }, [
      el("div", { class: "wiki-kicker-row" }, [
        el("span", { class: "wiki-tag wiki-tag-vita" }, t("dex_national_tag", { id: padDex(sp.id) })),
        el("span", { class: "wiki-tag" }, sp.hoennId !== null ? t("dex_hoenn_tag", { id: padDex(sp.hoennId) }) : t("dex_hoenn_none")),
        ...sp.types.map((tid) => makeTypeBadge(tid, pokedexData.types))
      ]),
      el("h1", { class: "wiki-h1" }, loc(sp.name)),
      el("div", { class: "wiki-spec-grid", id: "sec-dex-profile" }, [
        el("div", { class: "wiki-spec-box" }, [
          el("span", { class: "wiki-spec-box-label" }, t("dex_abilities")),
          el("strong", null, sp.abilities.map((aid) => loc(pokedexData.abilities[aid])).join(" / "))
        ]),
        el("div", { class: "wiki-spec-box" }, [
          el("span", { class: "wiki-spec-box-label" }, t("dex_catch_rate")),
          el("strong", null, String(sp.catchRate))
        ]),
        el("div", { class: "wiki-spec-box" }, [
          el("span", { class: "wiki-spec-box-label" }, t("dex_gender")),
          el("strong", null, formatGenderText(sp.gender))
        ])
      ])
    ])
  );

  // Base Stats section
  const statRows = [
    ["hp", t("dex_stat_hp"), sp.stats.hp],
    ["atk", t("dex_stat_atk"), sp.stats.atk],
    ["def", t("dex_stat_def"), sp.stats.def],
    ["spa", t("dex_stat_spa"), sp.stats.spa],
    ["spd", t("dex_stat_spd"), sp.stats.spd],
    ["spe", t("dex_stat_spe"), sp.stats.spe]
  ];
  const statsContainer = el("div", { class: "wiki-stats-list" });
  for (const [, label, val] of statRows) {
    const pct = Math.min(100, Math.round((val / 255) * 100));
    statsContainer.appendChild(
      el("div", { class: "wiki-stat-row" }, [
        el("span", { class: "wiki-stat-name" }, label),
        el("span", { class: "wiki-stat-val" }, String(val)),
        el("span", { class: "wiki-stat-track" }, el("span", { class: "wiki-stat-fill", style: `width: ${pct}%` }))
      ])
    );
  }
  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-dex-stats" }, [
      el("div", { class: "wiki-card-head", style: "margin-bottom: 12px;" }, [
        el("h2", { class: "wiki-h2", style: "margin: 0;" }, t("dex_stats_title")),
        el("span", { class: "wiki-tag wiki-tag-vita" }, `${t("dex_stat_bst")}: ${sp.stats.bst}`)
      ]),
      statsContainer
    ])
  );

  // Evolution Family & Conditions section
  const evoSection = el("section", { class: "wiki-section", id: "sec-dex-evo" }, [
    el("h2", { class: "wiki-h2" }, t("dex_evo_title"))
  ]);
  const familyRow = el("div", { class: "wiki-evo-family" });
  for (const memberId of sp.family) {
    const member = byId.get(memberId);
    if (!member) {
      continue;
    }
    familyRow.appendChild(
      el(
        "a",
        {
          href: `#/dex/${member.id}`,
          class: `wiki-chip-link${member.id === sp.id ? " wiki-chip-active" : ""}`
        },
        `#${padDex(member.id)} ${loc(member.name)}`
      )
    );
  }
  evoSection.appendChild(familyRow);

  if (sp.evolutionsFrom.length === 0 && sp.evolutionsTo.length === 0) {
    evoSection.appendChild(el("p", { class: "wiki-p" }, t("dex_evo_single")));
  } else {
    const evoList = el("ul", { class: "wiki-list" });
    for (const edge of sp.evolutionsFrom) {
      const src = byId.get(edge.source);
      if (src) {
        evoList.appendChild(
          el("li", null, [
            `${t("dex_evo_from")}: `,
            el("a", { href: `#/dex/${src.id}`, class: "wiki-link-inline" }, `#${padDex(src.id)} ${loc(src.name)}`),
            ` — ${formatEvoCondition(edge, pokedexData.items)}`
          ])
        );
      }
    }
    for (const edge of sp.evolutionsTo) {
      const dst = byId.get(edge.target);
      if (dst) {
        evoList.appendChild(
          el("li", null, [
            `${t("dex_evo_to")}: `,
            el("a", { href: `#/dex/${dst.id}`, class: "wiki-link-inline" }, `#${padDex(dst.id)} ${loc(dst.name)}`),
            ` — ${formatEvoCondition(edge, pokedexData.items)}`
          ])
        );
      }
    }
    evoSection.appendChild(evoList);
  }
  els.article.appendChild(evoSection);

  // Wild Encounters section
  const wildSection = el("section", { class: "wiki-section", id: "sec-dex-wild" }, [
    el("h2", { class: "wiki-h2" }, t("dex_wild_title"))
  ]);
  if (sp.wild.length === 0) {
    wildSection.appendChild(
      el("div", { class: "wiki-callout wiki-callout-info" }, [
        el("p", { class: "wiki-p", style: "color: var(--text-primary);" }, t("dex_no_wild_detail"))
      ])
    );
  } else {
    if (sp.wild.some((w) => w.timedModified)) {
      wildSection.appendChild(
        el("p", { class: "wiki-p" }, [
          `${t("dex_wild_timed_note")} `,
          el("a", { href: "#/mechanics", class: "wiki-link-inline" }, `${t("nav_mechanics")} →`)
        ])
      );
    }
    const tbody = el("tbody");
    for (const w of sp.wild) {
      const area = areaBySlug.get(w.area);
      const submap = submapById.get(w.submap);
      const subLabel = area && area.submaps.length > 1 && submap
        ? loc(submap.name)
        : (w.special ? getSpecialTagForWild(w.special) : "—");

      let minLv = 100;
      let maxLv = 0;
      const rateParts = [];
      if (w.phases.all) {
        minLv = w.phases.all.min;
        maxLv = w.phases.all.max;
        rateParts.push(`${t("phase_all")}: ${w.phases.all.rate}%`);
      } else {
        for (const pKey of ["morning", "day", "night", "base"]) {
          const pInfo = w.phases[pKey];
          if (pInfo) {
            minLv = Math.min(minLv, pInfo.min);
            maxLv = Math.max(maxLv, pInfo.max);
            rateParts.push(`${t(`phase_${pKey}`)}: ${pInfo.rate}%`);
          }
        }
      }
      const specialBadge = getSpecialTagForWild(w.special);
      const methodNode = specialBadge
        ? el("span", null, [formatMethodLabel(w.method, w.rod), " · ", el("span", { class: "wiki-tag" }, specialBadge)])
        : formatMethodLabel(w.method, w.rod);

      tbody.appendChild(
        el("tr", null, [
          el("td", null, area ? el("a", { href: `#/hoenn/${area.slug}`, class: "wiki-link-inline" }, loc(area.name)) : w.area),
          el("td", null, subLabel || "—"),
          el("td", null, methodNode),
          el("td", null, formatLevelRange(minLv, maxLv)),
          el("td", null, rateParts.join(" · "))
        ])
      );
    }
    wildSection.appendChild(
      el("div", { class: "wiki-table-wrap" }, [
        el("table", { class: "wiki-table" }, [
          el("thead", null, el("tr", null, [
            el("th", null, t("dex_col_area")),
            el("th", null, t("dex_col_subarea")),
            el("th", null, t("dex_col_method")),
            el("th", null, t("dex_col_levels")),
            el("th", null, t("dex_col_rates"))
          ])),
          tbody
        ])
      ])
    );
  }
  els.article.appendChild(wildSection);

  // Event & partner cross-links section
  if (sp.events.length > 0 || (sp.eventPartners && sp.eventPartners.length > 0)) {
    const evList = el("ul", { class: "wiki-list" });
    for (const evId of sp.events) {
      const ev = eventById.get(evId);
      if (ev) {
        evList.appendChild(
          el("li", null, [
            `${t("dex_event_catch_label")}: `,
            el("a", { href: `#/events/${ev.id}`, class: "wiki-link-inline" }, loc(ev.title)),
            ` (${loc(ev.subtitle)})`
          ])
        );
      }
    }
    for (const evId of sp.eventPartners || []) {
      const ev = eventById.get(evId);
      if (ev) {
        evList.appendChild(
          el("li", null, [
            `${t("dex_event_partner_label")}: `,
            el("a", { href: `#/events/${ev.id}`, class: "wiki-link-inline" }, loc(ev.title))
          ])
        );
      }
    }
    els.article.appendChild(
      el("section", { class: "wiki-section", id: "sec-dex-events" }, [
        el("h2", { class: "wiki-h2" }, t("dex_events_title")),
        evList
      ])
    );
  }

  els.article.appendChild(
    el("nav", { class: "wiki-pager-row", "aria-label": "Species navigation" }, [
      prevSp
        ? el("a", { href: `#/dex/${prevSp.id}`, class: "wiki-link-inline" }, `← #${padDex(prevSp.id)} ${loc(prevSp.name)}`)
        : el("a", { href: "#/dex", class: "wiki-link-inline" }, `← ${t("dex_all_btn")}`),
      nextSp
        ? el("a", { href: `#/dex/${nextSp.id}`, class: "wiki-link-inline" }, `#${padDex(nextSp.id)} ${loc(nextSp.name)} →`)
        : el("a", { href: "#/dex", class: "wiki-link-inline" }, t("dex_all_btn"))
    ])
  );
}

async function renderHoennIndex() {
  const [hoennData, pokedexData] = await Promise.all([fetchData("hoenn"), fetchData("pokedex")]);
  const spById = new Map(pokedexData.species.map((s) => [s.id, s]));

  const searchInput = el("input", {
    type: "search",
    id: "wiki-hoenn-search",
    class: "wiki-input",
    value: state.hoenn.query,
    placeholder: t("hoenn_search_placeholder"),
    "aria-label": t("hoenn_search_label")
  });
  const catSel = el("select", { class: "wiki-select", id: "wiki-hoenn-cat", "aria-label": t("hoenn_filter_cat") }, [
    el("option", { value: "all" }, t("hoenn_cat_all")),
    el("option", { value: "route" }, t("hoenn_cat_route")),
    el("option", { value: "town" }, t("hoenn_cat_town")),
    el("option", { value: "dungeon" }, t("hoenn_cat_dungeon")),
    el("option", { value: "underwater" }, t("hoenn_cat_underwater"))
  ]);
  catSel.value = state.hoenn.category;

  const timedCheck = el("input", { type: "checkbox", checked: state.hoenn.timedOnly });
  const resetBtn = el("button", { type: "button", class: "wiki-btn-ghost" }, t("dex_reset_filters"));
  const metaCount = el("p", { class: "wiki-muted-note", "aria-live": "polite" });
  const resultsGrid = el("div", { class: "wiki-card-grid", id: "wiki-hoenn-results" });

  const indexed = hoennData.areas.map((area) => {
    const monNames = area.speciesIds
      .map((sid) => {
        const sp = spById.get(sid);
        return sp ? `${sp.name.en} ${sp.name.es} #${padDex(sid)}` : "";
      })
      .join(" ");
    const subNames = area.submaps.map((sub) => `${sub.name.en} ${sub.name.es}`).join(" ");
    const timed = areaHasTimedModified(area);
    return {
      area,
      timed,
      norm: normalizeText(`${area.slug} ${area.name.en} ${area.name.es} ${subNames} ${monNames}`)
    };
  });

  function applyHoennFilters() {
    const needle = normalizeText(state.hoenn.query);
    const tokens = needle ? needle.split(/\s+/).filter(Boolean) : [];
    const hits = [];

    for (const row of indexed) {
      if (state.hoenn.category !== "all" && row.area.category !== state.hoenn.category) {
        continue;
      }
      if (state.hoenn.timedOnly && !row.timed) {
        continue;
      }
      if (tokens.length > 0 && !tokens.every((tok) => row.norm.includes(tok))) {
        continue;
      }
      hits.push(row);
    }

    metaCount.textContent = t("hoenn_showing", { shown: hits.length, total: hoennData.count });
    clearNode(resultsGrid);
    if (hits.length === 0) {
      resultsGrid.appendChild(el("p", { class: "wiki-p" }, t("hoenn_empty")));
      return;
    }

    const frag = document.createDocumentFragment();
    for (const { area, timed } of hits) {
      const badges = [el("span", { class: "wiki-tag" }, t("hoenn_species_count", { count: area.speciesIds.length }))];
      if (timed) {
        badges.push(el("span", { class: "wiki-tag wiki-tag-vita" }, t("hoenn_timed_badge")));
      }
      if (area.dexnavGroup) {
        badges.push(el("span", { class: "wiki-muted-note" }, `${t("hoenn_dexnav_group")} ${loc(area.dexnavGroup.name)}`));
      }
      frag.appendChild(
        el("a", { href: `#/hoenn/${area.slug}`, class: "wiki-card wiki-card-link" }, [
          el("div", { class: "wiki-card-head" }, [
            el("h2", { class: "wiki-card-title" }, loc(area.name)),
            el("span", { class: "wiki-tag" }, t(`hoenn_cat_${area.category}`))
          ]),
          el("div", { class: "wiki-chip-row" }, badges)
        ])
      );
    }
    resultsGrid.appendChild(frag);
  }

  searchInput.addEventListener("input", () => {
    state.hoenn.query = searchInput.value;
    applyHoennFilters();
  });
  catSel.addEventListener("change", () => {
    state.hoenn.category = catSel.value;
    applyHoennFilters();
  });
  timedCheck.addEventListener("change", () => {
    state.hoenn.timedOnly = timedCheck.checked;
    applyHoennFilters();
  });
  resetBtn.addEventListener("click", () => {
    state.hoenn.query = "";
    state.hoenn.category = "all";
    state.hoenn.timedOnly = false;
    searchInput.value = "";
    catSel.value = "all";
    timedCheck.checked = false;
    applyHoennFilters();
  });

  applyHoennFilters();

  setContents([
    { id: "sec-hoenn-controls", label: t("hoenn_search_label") },
    { id: "sec-hoenn-grid", label: t("hoenn_title") }
  ], [
    el("a", { href: "#/dex", class: "wiki-link-inline" }, `${t("nav_dex")} →`),
    el("a", { href: "#/mechanics", class: "wiki-link-inline" }, `${t("nav_mechanics")} →`)
  ]);

  clearNode(els.article);
  els.article.appendChild(
    el("nav", { class: "wiki-breadcrumbs", "aria-label": "Breadcrumb" }, [
      el("a", { href: "#/" }, t("nav_home")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("span", null, t("nav_hoenn"))
    ])
  );
  els.article.appendChild(
    el("section", { class: "wiki-hero-block" }, [
      el("h1", { class: "wiki-h1" }, t("hoenn_title")),
      el("p", { class: "wiki-lead" }, t("hoenn_lead")),
      el("div", { class: "wiki-search-card", id: "sec-hoenn-controls" }, [
        el("label", { for: "wiki-hoenn-search", class: "wiki-search-label" }, t("hoenn_search_label")),
        el("div", { class: "wiki-search-row" }, [searchInput, resetBtn]),
        el("div", { class: "wiki-filter-bar", style: "align-items: end;" }, [
          el("label", { class: "wiki-field" }, [el("span", { class: "wiki-field-label" }, t("hoenn_filter_cat")), catSel]),
          el("label", { class: "wiki-check-toggle", style: "min-height: 40px;" }, [
            timedCheck,
            el("span", null, t("hoenn_filter_timed"))
          ])
        ])
      ])
    ])
  );
  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-hoenn-grid" }, [
      el("div", { class: "wiki-results-meta" }, metaCount),
      resultsGrid
    ])
  );
}

function buildEncounterTable(entries, spById, methodTitle, note = null) {
  const block = el("div", { class: "wiki-method-block" }, [
    el("h4", { class: "wiki-h3" }, methodTitle)
  ]);
  if (note) {
    block.appendChild(el("p", { class: "wiki-muted-note", style: "margin-bottom: 8px;" }, note));
  }
  const tbody = el("tbody");
  for (const row of entries) {
    const sp = spById.get(row.species);
    const label = sp ? `#${padDex(sp.id)} ${loc(sp.name)}` : `#${row.species}`;
    tbody.appendChild(
      el("tr", null, [
        el("td", null, el("a", { href: `#/dex/${row.species}`, class: "wiki-link-inline" }, label)),
        el("td", null, formatLevelRange(row.min, row.max)),
        el("td", null, `${row.rate}%`)
      ])
    );
  }
  block.appendChild(
    el("div", { class: "wiki-table-wrap" }, [
      el("table", { class: "wiki-table" }, [
        el("thead", null, el("tr", null, [
          el("th", null, t("hoenn_col_species")),
          el("th", null, t("hoenn_col_levels")),
          el("th", null, t("hoenn_col_rate"))
        ])),
        tbody
      ])
    ])
  );
  return block;
}

function buildTimedComparisonTable(landBlock, spById, selectedPhase) {
  if (selectedPhase !== "all") {
    const list = selectedPhase === "base" ? landBlock.base : landBlock.timed[selectedPhase];
    return buildEncounterTable(list, spById, `${t("method_land")} · ${t(`hoenn_phase_${selectedPhase}`)}`);
  }

  const bySpecies = new Map();
  const ingest = (phaseKey, rows) => {
    for (const r of rows) {
      let item = bySpecies.get(r.species);
      if (!item) {
        item = { species: r.species, min: r.min, max: r.max, base: 0, morning: 0, day: 0, night: 0 };
        bySpecies.set(r.species, item);
      }
      item.min = Math.min(item.min, r.min);
      item.max = Math.max(item.max, r.max);
      item[phaseKey] = r.rate;
    }
  };
  ingest("base", landBlock.base);
  ingest("morning", landBlock.timed.morning);
  ingest("day", landBlock.timed.day);
  ingest("night", landBlock.timed.night);

  const rows = Array.from(bySpecies.values()).sort(
    (a, b) => Math.max(b.base, b.morning, b.day, b.night) - Math.max(a.base, a.morning, a.day, a.night) || a.species - b.species
  );
  const tbody = el("tbody");
  for (const r of rows) {
    const sp = spById.get(r.species);
    const label = sp ? `#${padDex(sp.id)} ${loc(sp.name)}` : `#${r.species}`;
    tbody.appendChild(
      el("tr", null, [
        el("td", null, el("a", { href: `#/dex/${r.species}`, class: "wiki-link-inline" }, label)),
        el("td", null, formatLevelRange(r.min, r.max)),
        el("td", null, r.base ? `${r.base}%` : "—"),
        el("td", null, r.morning ? `${r.morning}%` : "—"),
        el("td", null, r.day ? `${r.day}%` : "—"),
        el("td", null, r.night ? `${r.night}%` : "—")
      ])
    );
  }
  return el("div", { class: "wiki-method-block" }, [
    el("h4", { class: "wiki-h3" }, t("method_land")),
    el("div", { class: "wiki-table-wrap" }, [
      el("table", { class: "wiki-table" }, [
        el("thead", null, el("tr", null, [
          el("th", null, t("hoenn_col_species")),
          el("th", null, t("hoenn_col_levels")),
          el("th", null, t("hoenn_col_base")),
          el("th", null, t("hoenn_col_morning")),
          el("th", null, t("hoenn_col_day")),
          el("th", null, t("hoenn_col_night"))
        ])),
        tbody
      ])
    ])
  ]);
}

async function renderHoennDetail(rawSlug) {
  const [hoennData, pokedexData, eventsData] = await Promise.all([
    fetchData("hoenn"),
    fetchData("pokedex"),
    fetchData("events")
  ]);

  const spById = new Map(pokedexData.species.map((s) => [s.id, s]));
  const areaBySlug = new Map(hoennData.areas.map((a) => [a.slug, a]));
  const eventById = new Map(eventsData.events.map((e) => [e.id, e]));

  const normSlug = String(rawSlug || "").toLowerCase();
  const fallbackRoute = normSlug.replace(/^route-(\d+)$/, "route$1");
  const area = areaBySlug.get(normSlug) || areaBySlug.get(fallbackRoute);
  if (!area) {
    renderNotFound(`#/hoenn/${rawSlug}`);
    return;
  }

  const hasTimed = areaHasTimedModified(area);
  const toc = [
    { id: "sec-area-species", label: t("hoenn_species_index") },
    { id: "sec-area-encounters", label: t("hoenn_encounters_title") }
  ];
  for (const sub of area.submaps) {
    if (area.submaps.length > 1) {
      toc.push({ id: `sub-${sub.id}`, label: loc(sub.name) });
    }
  }

  setContents(toc, [
    el("a", { href: "#/hoenn", class: "wiki-link-inline" }, `← ${t("hoenn_all_btn")}`)
  ]);
  clearNode(els.article);

  els.article.appendChild(
    el("nav", { class: "wiki-breadcrumbs", "aria-label": "Breadcrumb" }, [
      el("a", { href: "#/" }, t("nav_home")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("a", { href: "#/hoenn" }, t("nav_hoenn")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("span", null, loc(area.name))
    ])
  );

  const badges = [el("span", { class: "wiki-tag wiki-tag-vita" }, t(`hoenn_cat_${area.category}`))];
  if (area.coords) {
    badges.push(el("span", { class: "wiki-tag" }, `Map (${area.coords.x}, ${area.coords.y})`));
  }
  if (hasTimed) {
    badges.push(el("span", { class: "wiki-tag wiki-tag-vita" }, t("hoenn_timed_badge")));
  }

  const hero = el("section", { class: "wiki-hero-block" }, [
    el("div", { class: "wiki-kicker-row" }, badges),
    el("h1", { class: "wiki-h1" }, loc(area.name))
  ]);

  if (area.dexnavGroup) {
    hero.appendChild(
      el("p", { class: "wiki-p" }, [
        `${t("hoenn_dexnav_group")} `,
        el("a", { href: `#/hoenn/${area.dexnavGroup.slug}`, class: "wiki-link-inline" }, loc(area.dexnavGroup.name))
      ])
    );
  }
  if (area.linkedSpecialAreas && area.linkedSpecialAreas.length > 0) {
    const linkNodes = [];
    area.linkedSpecialAreas.forEach((childSlug, idx) => {
      const child = areaBySlug.get(childSlug);
      if (child) {
        if (idx > 0) {
          linkNodes.push(" · ");
        }
        linkNodes.push(el("a", { href: `#/hoenn/${child.slug}`, class: "wiki-link-inline" }, loc(child.name)));
      }
    });
    if (linkNodes.length > 0) {
      hero.appendChild(el("p", { class: "wiki-p" }, [`${t("hoenn_linked_special")} `, ...linkNodes]));
    }
  }
  if (area.relatedEvents && area.relatedEvents.length > 0) {
    const evNodes = [];
    area.relatedEvents.forEach((evId, idx) => {
      const ev = eventById.get(evId);
      if (ev) {
        if (idx > 0) {
          evNodes.push(" · ");
        }
        evNodes.push(el("a", { href: `#/events/${ev.id}`, class: "wiki-link-inline" }, loc(ev.title)));
      }
    });
    if (evNodes.length > 0) {
      hero.appendChild(el("p", { class: "wiki-p" }, [`${t("hoenn_related_events")} `, ...evNodes]));
    }
  }
  els.article.appendChild(hero);

  // Species chip index
  const speciesChips = el("div", { class: "wiki-chip-row" });
  for (const sid of area.speciesIds) {
    const sp = spById.get(sid);
    if (sp) {
      speciesChips.appendChild(
        el("a", { href: `#/dex/${sp.id}`, class: "wiki-chip-link" }, `#${padDex(sp.id)} ${loc(sp.name)}`)
      );
    }
  }
  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-area-species" }, [
      el("h2", { class: "wiki-h2" }, t("hoenn_species_index")),
      speciesChips
    ])
  );

  // Encounters section (+ interactive clock phase switcher if area uses Timed Encounters)
  const encSection = el("section", { class: "wiki-section", id: "sec-area-encounters" }, [
    el("h2", { class: "wiki-h2" }, t("hoenn_encounters_title"))
  ]);
  const submapsWrap = el("div");

  function renderSubmaps() {
    clearNode(submapsWrap);
    for (const sub of area.submaps) {
      const card = el("div", { class: "wiki-submap-card", id: `sub-${sub.id}` }, [
        el("h3", { class: "wiki-h2", style: "font-size: 1.1rem;" }, loc(sub.name))
      ]);
      if (sub.special === "mirage_island") {
        card.appendChild(el("div", { class: "wiki-callout wiki-callout-info" }, el("p", { class: "wiki-p", style: "color: var(--text-primary);" }, t("hoenn_note_mirage"))));
      } else if (sub.special === "altering_cave_default") {
        card.appendChild(el("p", { class: "wiki-muted-note" }, t("hoenn_note_altering_default")));
      } else if (sub.special === "altering_cave_gift") {
        card.appendChild(el("p", { class: "wiki-muted-note" }, t("hoenn_note_altering_gift")));
      }

      const enc = sub.encounters;
      if (enc.land) {
        if (enc.land.timedModified) {
          card.appendChild(buildTimedComparisonTable(enc.land, spById, state.hoenn.phase));
        } else {
          card.appendChild(buildEncounterTable(enc.land.entries, spById, t("method_land"), t("hoenn_same_all_hours")));
        }
      }
      if (enc.water) {
        card.appendChild(buildEncounterTable(enc.water.entries, spById, t("method_water"), t("hoenn_same_all_hours")));
      }
      if (enc.rock) {
        card.appendChild(buildEncounterTable(enc.rock.entries, spById, t("method_rock"), t("hoenn_same_all_hours")));
      }
      if (enc.fishing) {
        for (const rod of ["old_rod", "good_rod", "super_rod"]) {
          if (enc.fishing[rod] && enc.fishing[rod].length > 0) {
            card.appendChild(buildEncounterTable(enc.fishing[rod], spById, formatMethodLabel("fishing", rod), t("hoenn_same_all_hours")));
          }
        }
      }
      if (enc.specialFishing && enc.specialFishing.length > 0) {
        const rows = enc.specialFishing.map((sf) => ({
          species: sf.species,
          min: sf.min,
          max: sf.max,
          rate: 50
        }));
        card.appendChild(
          buildEncounterTable(rows, spById, `${t("method_fishing")} — ${t("hoenn_special_tag_feebas")}`, t("hoenn_note_feebas"))
        );
      }
      submapsWrap.appendChild(card);
    }
  }

  if (hasTimed) {
    const phaseBtns = [];
    const phaseTabs = el("div", { class: "wiki-phase-tabs", role: "group", "aria-label": t("hoenn_phase_label") });
    const phaseOptions = [
      ["all", t("hoenn_phase_compare")],
      ["morning", t("hoenn_phase_morning")],
      ["day", t("hoenn_phase_day")],
      ["night", t("hoenn_phase_night")],
      ["base", t("hoenn_phase_base")]
    ];
    for (const [pKey, pLabel] of phaseOptions) {
      const btn = el("button", {
        type: "button",
        class: "wiki-phase-btn",
        "aria-pressed": state.hoenn.phase === pKey ? "true" : "false"
      }, pLabel);
      btn.addEventListener("click", () => {
        state.hoenn.phase = pKey;
        for (const b of phaseBtns) {
          b.node.setAttribute("aria-pressed", b.key === pKey ? "true" : "false");
        }
        renderSubmaps();
      });
      phaseBtns.push({ key: pKey, node: btn });
      phaseTabs.appendChild(btn);
    }
    encSection.appendChild(el("p", { class: "wiki-muted-note", style: "margin-bottom: 8px;" }, t("hoenn_phase_label")));
    encSection.appendChild(phaseTabs);
  }

  renderSubmaps();
  encSection.appendChild(submapsWrap);
  els.article.appendChild(encSection);
}

async function renderGuides() {
  const data = await fetchData("guides");
  const toc = data.sections.map((sec) => ({ id: `sec-guide-${sec.id}`, label: loc(sec.title) }));

  setContents(toc, [
    el("a", { href: "../#builder", class: "wiki-link-inline" }, `${t("nav_builder")} →`),
    el("a", { href: data.releaseUrl, target: "_blank", rel: "noopener noreferrer", class: "wiki-link-inline" }, `${t("guides_release_cta")} ↗`)
  ]);
  clearNode(els.article);

  els.article.appendChild(
    el("nav", { class: "wiki-breadcrumbs", "aria-label": "Breadcrumb" }, [
      el("a", { href: "#/" }, t("nav_home")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("span", null, t("nav_guides"))
    ])
  );
  els.article.appendChild(
    el("section", { class: "wiki-hero-block" }, [
      el("h1", { class: "wiki-h1" }, t("guides_title")),
      el("p", { class: "wiki-lead" }, t("guides_lead"))
    ])
  );

  for (const sec of data.sections) {
    const sectionEl = el("section", { class: "wiki-section", id: `sec-guide-${sec.id}` }, [
      el("div", { class: "wiki-kicker-row" }, el("span", { class: "wiki-tag wiki-tag-vita" }, loc(sec.kicker))),
      el("h2", { class: "wiki-h2" }, loc(sec.title)),
      el("p", { class: "wiki-p" }, loc(sec.summary))
    ]);

    if (sec.capture) {
      sectionEl.appendChild(makeCaptureFigure(sec.capture));
    }
    if (sec.steps) {
      const ol = el("ol", { class: "wiki-list" });
      for (const s of loc(sec.steps)) {
        ol.appendChild(el("li", null, s));
      }
      sectionEl.appendChild(ol);
    }
    if (sec.items) {
      const ul = el("ul", { class: "wiki-list" });
      for (const item of loc(sec.items)) {
        ul.appendChild(el("li", null, item));
      }
      sectionEl.appendChild(ul);
    }
    if (sec.roms) {
      const tbody = el("tbody");
      for (const r of sec.roms) {
        tbody.appendChild(
          el("tr", null, [
            el("td", null, el("code", null, r.code)),
            el("td", null, loc(r.lang)),
            el("td", null, el("code", null, r.sha1))
          ])
        );
      }
      sectionEl.appendChild(el("h3", { class: "wiki-h3", style: "margin-top: 14px;" }, loc(sec.romTableTitle)));
      sectionEl.appendChild(
        el("div", { class: "wiki-table-wrap" }, [
          el("table", { class: "wiki-table" }, [
            el("thead", null, el("tr", null, [
              el("th", null, t("guides_rom_code")),
              el("th", null, t("guides_rom_lang")),
              el("th", null, t("guides_rom_sha1"))
            ])),
            tbody
          ])
        ])
      );
    }
    if (sec.controls) {
      const tbody = el("tbody");
      for (const row of sec.controls) {
        tbody.appendChild(
          el("tr", null, [
            el("td", null, el("strong", null, loc(row.btn))),
            el("td", null, loc(row.act))
          ])
        );
      }
      sectionEl.appendChild(
        el("div", { class: "wiki-table-wrap" }, [
          el("table", { class: "wiki-table" }, [
            el("thead", null, el("tr", null, [
              el("th", null, t("guides_col_button")),
              el("th", null, t("guides_col_action"))
            ])),
            tbody
          ])
        ])
      );
    }
    if (sec.faq) {
      for (const item of sec.faq) {
        sectionEl.appendChild(
          el("div", { class: "wiki-callout" }, [
            el("h3", { class: "wiki-h3" }, loc(item.q)),
            el("p", { class: "wiki-p" }, loc(item.a))
          ])
        );
      }
    }
    if (sec.cta) {
      sectionEl.appendChild(
        el("p", { class: "wiki-p", style: "margin-top: 14px;" }, [
          el("a", { href: sec.cta.href, class: "wiki-link-inline" }, loc(sec.cta.label))
        ])
      );
    }
    els.article.appendChild(sectionEl);
  }
}

async function renderChanges() {
  const data = await fetchData("changes");
  const toc = [
    ...data.highlights.map((h) => ({ id: `sec-${h.id}`, label: loc(h.title) })),
    { id: "sec-caveats", label: t("changes_caveats_title") },
    { id: "sec-credits", label: t("changes_credits_title") }
  ];

  setContents(toc, [
    el("a", { href: data.releaseUrl, target: "_blank", rel: "noopener noreferrer", class: "wiki-link-inline" }, `${t("guides_release_cta")} ↗`),
    el("a", { href: "../#builder", class: "wiki-link-inline" }, `${t("nav_builder")} →`)
  ]);
  clearNode(els.article);

  els.article.appendChild(
    el("nav", { class: "wiki-breadcrumbs", "aria-label": "Breadcrumb" }, [
      el("a", { href: "#/" }, t("nav_home")),
      el("span", { "aria-hidden": "true" }, "/"),
      el("span", null, t("nav_changes"))
    ])
  );
  els.article.appendChild(
    el("section", { class: "wiki-hero-block" }, [
      el("div", { class: "wiki-kicker-row" }, [
        el("span", { class: "wiki-tag wiki-tag-vita" }, `${data.baseline.version} · GAME ${data.baseline.gameCommit} · SITE ${data.baseline.commit}`)
      ]),
      el("h1", { class: "wiki-h1" }, t("changes_title")),
      el("p", { class: "wiki-lead" }, t("changes_lead"))
    ])
  );

  for (const hl of data.highlights) {
    const ul = el("ul", { class: "wiki-list" });
    for (const line of loc(hl.bullets)) {
      ul.appendChild(el("li", null, line));
    }
    els.article.appendChild(
      el("section", { class: "wiki-section", id: `sec-${hl.id}` }, [
        el("div", { class: "wiki-kicker-row" }, el("span", { class: "wiki-tag wiki-tag-vita" }, hl.tag)),
        el("h2", { class: "wiki-h2" }, loc(hl.title)),
        hl.capture ? makeCaptureFigure(hl.capture) : null,
        ul
      ])
    );
  }

  const cavList = el("ul", { class: "wiki-list" });
  for (const line of loc(data.caveats)) {
    cavList.appendChild(el("li", null, line));
  }
  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-caveats" }, [
      el("h2", { class: "wiki-h2" }, t("changes_caveats_title")),
      el("div", { class: "wiki-callout wiki-callout-info" }, cavList)
    ])
  );

  const tbody = el("tbody");
  for (const cr of data.credits) {
    tbody.appendChild(
      el("tr", null, [
        el("td", null, el("a", { href: cr.url, target: "_blank", rel: "noopener noreferrer", class: "wiki-link-inline" }, cr.name)),
        el("td", null, loc(cr.role)),
        el("td", null, el("code", null, cr.license))
      ])
    );
  }
  els.article.appendChild(
    el("section", { class: "wiki-section", id: "sec-credits" }, [
      el("h2", { class: "wiki-h2" }, t("changes_credits_title")),
      el("div", { class: "wiki-table-wrap" }, [
        el("table", { class: "wiki-table" }, [
          el("thead", null, el("tr", null, [
            el("th", null, t("changes_col_contributor")),
            el("th", null, t("changes_col_scope")),
            el("th", null, t("changes_col_license"))
          ])),
          tbody
        ])
      ])
    ])
  );
}

function renderNotFound(rawHash) {
  setContents([]);
  clearNode(els.article);
  const recoveryLinks = getNavItems().map((item) => el("a", { href: item.href, class: "wiki-chip-link" }, t(item.labelKey)));
  recoveryLinks.push(el("a", { href: "../#builder", class: "wiki-chip-link" }, t("nav_builder")));

  els.article.appendChild(
    el("div", { class: "wiki-alert-error", role: "alert" }, [
      el("h1", { class: "wiki-h2" }, t("not_found_title")),
      el("p", { class: "wiki-p", style: "color: var(--text-primary);" }, `${t("not_found_desc")} ${rawHash}`),
      el("p", { class: "wiki-p" }, t("not_found_recover")),
      el("div", { class: "wiki-chip-row", style: "margin-top: 12px;" }, recoveryLinks)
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
    } else if (route.page === "dex") {
      await renderDexIndex();
    } else if (route.page === "dex-detail") {
      await renderDexDetail(route.ref);
    } else if (route.page === "hoenn") {
      await renderHoennIndex();
    } else if (route.page === "hoenn-detail") {
      await renderHoennDetail(route.slug);
    } else if (route.page === "guides") {
      await renderGuides();
    } else if (route.page === "changes") {
      await renderChanges();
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
