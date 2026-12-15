# User interface

Type: reference · Audience: developers · Status: current
Verified against: `24eeefaa`

The port's menus, dialogue boxes, battle HUD and the scenes it replaces are the new UI
(`src/platform/ui/`), drawn natively over the 3D world, with six menu themes (GBA by default). It is the only
menu system: the old 3DS-style Vita menu (`vita_ui*.c`) was removed on 2026-11-13. Where the new UI
has no screen, or cannot open one, the game's own GBA screen is used:

- START in link and Union rooms and the Battle Pike opens the game's START menu
  (`Ui_OwnsFieldStart`): its entries there (link cards...) are not the hub's. In the Battle Pyramid
  the hub is the START menu, with the Pyramid's entries (see "Battle Pyramid").
- Any battle bag or party screen the UI cannot open falls back to the game's
  (`battle_controller_player.c`).
- The link half-party choice (Cable Club, Union Room) stays the game's.
- Decoration shops (`MART_TYPE_DECOR` / `MART_TYPE_DECOR2`) are BUY-only in the new UI, as in the game.
- The title's main menu (CONTINUE, NEW GAME, OPTION, MYSTERY GIFT, `main_menu.c`) stays the
  game's, with the start-up scenes; its OPTION opens the new options screen hosted
  (`Ui_OpenOptionsHosted`).
- If the UI atlas cannot be loaded, every menu is the game's.

Button mapping, fast forward, always-run and the save path are in
`src/platform/vita/vita_controls.c`. Holding the 4-button soft-reset chord (`A + B + Start + Select`, mapped to
`X + O + Start + Select` by default) bypasses `Ui_OwnsFieldStart()` and the Hub opening on `START` so soft reset
works in the overworld as well as on the title screen and in battle (`sMaskSoftResetChord` in `sdl2.c` masks the
chord after a reset until at least one button is released).

## New UI (`src/platform/ui/`)

Core 1 (the game thread) runs `Ui_Tick` between game frames and builds a draw list; Core 0 draws
it in one call over one `UI_TEX_W`×`UI_TEX_H` RGBA8888 texture: the fixed atlas `assets/ui2/ui_atlas.bin`
on top (at most `UI_FIXED_MAX_H` rows; its height depends on the build's language, whose extra letters it
holds), then 64×64 cells for sprites decoded at run time from `UiAssets_CellsY` (the atlas height rounded
up to `UI_CELL`) to the bottom, `UiAssets_CellCount` of them, fixed once the atlas is loaded. See
[THREADS.md](THREADS.md) and [RENDERING.md](RENDERING.md).

| Files | Role |
|---|---|
| `ui_core.c`, `ui_draw.c`, `ui_render.c`, `ui_assets.c`, `ui_sprites.c` | Screen stack, input, draw list, texture, atlas, sprite cache |
| `ui_theme.c` | Six menu themes (`GBA`, `RED`, `EMERALD`, `CRYSTAL`, `TROPICAL`, `ROYAL`; order of `UI_THEME_*`): colour tokens, box geometry, battle HUD tokens and baked font face IDs |
| `ui_widgets.c`, `ui_kit.c` | Boxes, rows, buttons, lists, popups, toasts |
| `ui_scr_*.c` | Screens: START hub, Pokédex, party, bag, PokéNav, trainer card, options, Nuzlocke, mart, PC boxes, player's PC (items, mailbox, decorations), naming keyboard, Easy Chat, berry choice, forget a move, choose a Pokémon, Pokéblock case (`ui_scr_pokeblock.c`) |
| `ui_mirror.c`, `ui_sign.c` | Dialogue, YES/NO, multichoice, the field's list menus (`ListMenu_GetFieldListForUi`: scrollable multichoice, shop and frontier lists) and the info boxes (`sInfoBoxes`: money, coins) (including 2D evolution, egg-hatch and trade dialogue mirrors), plus zone signs |
| `ui_battle_hud.c`, `ui_game_battle.c` | Battle HUD (plates, party balls, messages, commands, moves, targets, level up) and the battle bag / party |
| `ui_game*.c` | Game data and actions used by the screens |
| `ui_stall.c` | Diagnostic: writes `ui_stall.log` when the UI stops updating for more than 100 ms |

### Opening modes (`ui_core.c`)

- **Field overlay (`Open`)**: opened from the overworld with START / Square (`LockPlayerFieldControls`).
- **Script-driven (`UiCore_OpenFromScript`)**: opened by field script tasks (Poké Mart and decoration shops, PC boxes, player's PC, the "choose a POKéMON" kinds of `ui_scr_choose.c` — tutor, Day Care, generic, contest entry, Move Relearner, the Battle Pyramid's held items, the Battle Frontier's half party — each a row of its `sKinds` table, the Battle Pyramid lobby's full bag, `Ui_OpenPyramidBagToss`, and Mr. Stone's PokéNav tutorial, `Ui_OpenPokenavTutorial` from `OpenPokenavForTutorial`, on MATCH CALL until a call is made); the game task waits for `!Ui_IsOpen()`.
- **Hosted full-screen (`UiCore_OpenHosted` / `CB2_UiHost`)**: replaces a GBA scene run from `gMain.callback2` (naming screen, Easy Chat — every type; the rules of the Bard's song and the Quiz Lady's screens come from `easy_chat.c`'s `EasyChat_Ui*` —, the wall maps of Hoenn, `Ui_OpenTownMap` from `FieldShowRegionMap`, as the PokéNav's map only, Berry Blender / Berry Crush choice, title-menu options, the Pokéblock case of the Safari feeder and the Contest Lady, forget a move — also with no new move for the Move Deleter —, the Move Relearner, and the bag's CHOOSE mode for the bags scripts open, `Ui_OpenBagChoice` from `GoToBagMenu`, whose rules stay in `item_menu.c`'s `ItemMenu_*ForUi`) while keeping GBA sprites and tasks alive and running scene resets before opening.
- **To a GBA scene and back (`UiCore_CloseToScene`, `UiCore_CloseToSceneInWindow`, `UiCore_ReopenAfterField`)**: screens on the field hand over to a GBA scene (the Pokéblock eating scene, the berry tag of the bag's CHECK TAG, the recorded battle of the trainer card's RECORD page); the whole stack of screens is kept and opens again as it was when the field comes back (each screen's `resume` refreshes its data). In a window (feeding from the PokéNav CONDITION tab) the scene is drawn in `UI_SCENE_WIN_*` (`GameFrameOverlay.gbaWindow`, `RenderGameTexture`) inside the theme's frame.
- **Battle menu (`UiGame_OpenBattleMenu`)**: opened over the battle (bag — the PYRAMID BAG in the Battle Pyramid —, party, the Safari battle's Pokéblock case, and the Pokédex page after a catch, `Ui_OpenCaughtDexPage` from `Cmd_displaydexinfo`); the battle waits for `!Ui_IsOpen()`.

### Text (`ui_assets.c`, `ui_game.c`)

UI strings are UTF-8. `NextCodepoint` decodes any sequence (a malformed or cut one draws `?`).
Each font maps Latin-1 through `UiFont.map` and code points above it through a sorted slice of
`sExtGlyphs`, both built once in `UiAssets_Load`. A letter the font lacks is drawn by `GlyphOf` as
its fallback (`FoldCodepoint`: the same letter without its accent, `…` as `.`, `✕` as `X`), else
`?`; missing control codes leave a gap. Game text reaches the UI through `UiGame_Text`, which turns
the GBA charmap into UTF-8 (`GbaToCodepoint`, the European letters included; `PutCodepoint` never
cuts a letter at the end of the buffer). `UiW_TextWrappedF` breaks lines between whole letters only.

### Languages (`ui_locale.c`)

A build has one language, `VITA_LOCALE` (a code of `tools/locales/languages.json`, the only list of
languages; [../guides/BUILD.md](../guides/BUILD.md)). Every string a screen shows is English in the
code and goes through `UI_TR` (a literal; the answer is kept per call site) or the catalog lookup of
`ui_locale.h` (a string kept in a table, marked `UI_N`). The English text is the key: in a non-English
build `UiLocale_Load` reads `ui2/locale.bin` once in `Ui_Init`, before the game
thread starts, and a string with no entry stays English; the English build has no catalog and both
return their argument. `tools/locales/extract_ui.py` lists every `UI_TR` / `UI_N` string in
`tools/locales/en/ui.json`; `tools/locales/compile_ui.py` turns a language's
`tools/locales/<code>/ui.json` into `locale.bin`, refusing printf conversions that differ from the
English ones and letters the language does not list, and reports missing and much wider strings
in `locale.bin.txt` next to it. Heights and weights follow the language's `units` (metres and kilograms in a metric build). The game's own text comes from the same language: see
[../guides/ADDING_A_LANGUAGE.md](../guides/ADDING_A_LANGUAGE.md).

### Build version on the main menu (`ui_core.c`)

While the title main menu list is up (`MainMenu_IsShown` in `main_menu.c`, which tells it apart from the Birch speech that also runs under `CB2_MainMenu`), the overlay draws `gVitaBuildVersion` right-aligned at the bottom right (`DrawMainMenuVersion`). The string is `git describe --tags --always` (no `--dirty`: the build runs MSYS2's git, which would count Windows line endings as changes), written each build into a generated source file in the build folder by `tools/version/game_version.cmake` (the `game_version` target); without git history it reads `unknown`.

### Themes (`ui_theme.c`)

Each theme also names the GBA text window frame (`UiTheme.gbaWindowFrame`) that the full-screen GBA
scenes use with it: `text_window.c` reads `TextWindow_PlayerFrameType`, which returns
`Ui_GbaWindowFrame` while the UI is enabled, so the save's OPTIONS frame is never rewritten.

In the GBA theme every screen is a GBA page. The screens with their own GBA layout draw it
(`UiW_GbaTopBar`, `UiW_GbaHelpBadge`...); the others get it from the kit: `UiKit_HeaderAs` draws the
GBA top bar with the screen's section (backdrop and icon), its tab in the pager (L / R on the
pager take the neighbouring tabs through `UiKit_TabHit`; one tab is the page's title) and turns
the footer guides and the header value into the bar's help badges (`UiW_GbaPageStart`,
`UiW_GbaPageFlush`, reset and flushed by the core around each build). Badges and value always fit
the bar: their labels shrink, then only the keys show; titles that do not fit in PS2P use VT323. A
paged screen's pager (`UiW_GbaTopBarPages`) is as wide as its longest page name in the build's
language (`UiW_GbaPagerWidth`, between `UI_GBA_PAGER_W_MIN` and `UI_GBA_PAGER_W_MAX`), so it keeps one
width while the pages change.

Selected in `OPTIONS > GENERAL > DISPLAY > MENU COLOR` (extra `"ui_theme"`):

| Theme | Characteristics | Fonts |
|---|---|---|
| `GBA` (default) | Gen 3 look: translucent teal frame, GBA bevel and shadow | VT323 (antialiased) |
| `RED` | Chamfered dark-slate corners, diagonal frame stripes, red highlight bar | Saira Condensed |
| `EMERALD` | Warm paper panels, double bevel, dark teal frame | Press Start 2P + VT323 |
| `CRYSTAL` | Cool ice panels, glossy pill highlights | M PLUS Rounded 1c |
| `TROPICAL` | Warm sand panels, coral/amber pills, heavy dark outlines | Fredoka |
| `ROYAL` | Deep emerald-and-gold forest aesthetic, chamfered selection bar | Exo 2 |

Design mocks: [design/stitch/](../../design/stitch/README.md) (`?theme=` previews each theme). The atlas
is built by `tools/ui2/build_atlas.py`.

### Pokéblock case (`ui_scr_pokeblock.c`)

Replaces `pokeblock.c`'s screen in its four modes (`PBLOCK_CASE_*`), laid out as the bag: from the
bag's USE (pushed over it) or SELECT (`Ui_OpenPokeblockCaseField`), in a Safari battle
(`Ui_OpenPokeblockCaseBattle`, a battle menu), and for the Safari feeder and the Contest Lady
(`Ui_OpenPokeblockCase`, hosted, from `OpenPokeblockCase`). Every action calls `pokeblock.c`'s
`PokeblockCase_*ForUi`, the GBA case's own code, so both leave the same game state. Sprites come
from the game's graphics at run time (`UiSpr_Pokeblock` with each colour's palette,
`UiSpr_PokeblockCase`). USE on the field opens the FEED step, drawn with the PokéNav CONDITION
screen's pieces (`UiCond_*` in `ui_scr_nav.c`) plus what the block would add
(`UiGame_PokeblockGains`); YES closes the UI and plays the GBA eating scene (`pokeblock_feed.c`),
then the field comes back and the FEED step reopens with the result (`CB2_AfterFeedScene`).

### PC boxes: QUICK (`ui_scr_pc.c`)

SELECT switches the cursor to QUICK (green; the GBA's auto action, `sAutoActionOn`) in every mode:
✕ then does at once the first entry of the menu `OpenActions` builds (`QuickAction`): WITHDRAW,
STORE, MOVE / put down, or TAKE / GIVE in MOVE ITEMS.

### Remote PC

With REMOTE PC enabled under OPTIONS > WORLD, the 3D field hub offers a PC entry outside the
Safari Game, Battle Pike and Battle Pyramid. The entry uses the box mover mode. Navigation
checks stack capacity before preparing the remote context and invoking the screen's enter callback.
Backing out returns to the hub. Box naming leaves and restores the same field menu stack and
cursor. The normal PC keeps its existing field script and return path.

### Box summary (`ui_scr_pc.c`, `ui_scr_party.c`)

The PC's SUMMARY pushes the party screen as the summary only (`UiParty_PushSummary`): ↑ / ↓ go
through the POKéMON, ○ goes back to the boxes on the one looked at last (`UiParty_LastViewed`). The
summary readers of `ui_game.c` (`UiGame_Mon`, `UiGame_Summary`, `UiGame_Move`,
`UiGame_MonStatusIcon`, `UiGame_SwapMoves`) read a view: the party, or the current box's POKéMON
(`UiGame_ViewBox`, copies made with `BoxMonToMon` as the GBA summary of a box, empty slots left
out); a move reorder is written back to the box. The UI's close and reset return the view to the
party (`UiGame_ViewParty`).

### Easy Chat (`ui_scr_easychat.c`)

Every type of `easy_chat.c`, laid out from the type's columns and rows (a 2x5 message, the mail and
the quiz question, shows 9 words, as `PrintCurrentPhrase`) with the buttons in a table. The rules of
each type are the game's (`EasyChat_Ui*`): the Bard's song deletes no word and asks at once whether
the song is right; the Quiz Lady's screens get a fourth button to the other screen of the pair
(`EasyChat_UiQuizSwitch`), and the quiz question being answered can only be read.

### Frontier Pass pages (`ui_scr_card.c`)

With `FLAG_SYS_FRONTIER_PASS` the trainer card adds the pass's MAP (the map composed from the
pass's own graphics, `UiSpr_FrontierMap`: only the map area of the GBA screen, `UI_FRONTIER_MAP_X0`
to `UI_FRONTIER_MAP_H`, without its frame and text boxes, at x4; each facility marked and described
from `FrontierPass_LandmarkForUi`, chosen from the list or by a tap on its marker) and RECORD (the recorded battle, played by
`FrontierPass_PlayRecordForUi` through `UiCore_CloseToScene`; the card opens again on that page).

### Battle Pyramid (`ui_scr_hub.c`, `ui_scr_bag.c`, `ui_scr_choose.c`)

The hub is the START menu on the Pyramid's floors with the game's entries (`BuildBattlePyramidStartMenu`):
POKéMON, BAG, the trainer card, REST (the save, then `SoftResetInBattlePyramid` once it is safe),
RETIRE (`gText_BattlePyramidConfirmRetire`, then the `BattlePyramid_Retire` script) and OPTION; the
floor (`StartMenu_PyramidFloorForUi`) takes the REPEL capsule. The bag there is the PYRAMID BAG
(`UiGame_PocketItems`, `UiGame_BagRemove`), in the field and in battle. Leaving with a full bag, the
lobby's script opens the PYRAMID BAG with TOSS only (`UiGame_UsePyramidBag` off the floors) and the
party with TAKE ITEM / TOSS for the held items (party_menu.c's `PartyMenu_TakeHeldItemForUi` and the
toss pair).

### Battle Frontier half party (`ui_scr_choose.c`)

`ChoosePartyForBattleFrontier` (the Frontier facilities and the Battle Tents) opens the choose screen
in its half-party kind: choosing an able POKéMON enters it or takes it out of the order, CONFIRM (or
START) runs the game's checks and ○ asks the facility's cancel question. Everything goes through
party_menu.c (`PartyMenu_HalfParty*ForUi`, `gSelectedOrderFromParty`), so VAR_RESULT and the order
are what the GBA screen leaves.

### Field item actions from the bag (`ui_game_items.c`)

`UiGame_UseFromBag` handles `ITEM_POWDER_JAR`, `ITEM_WHITE_FLUTE` and `ITEM_BLACK_FLUTE` directly inside the native bag with in-bag toasts, and pre-validates `ITEM_WAILMER_PAIL` (`CanUseWailmerPailOnField`) and fishing rods (`CanFishOnField`) before closing the UI so unusable field actions show feedback without dismissing the bag. When handing off to a GBA field item callback, `AfterClose_FieldFunc` locks field controls and NPCs (`LockPlayerFieldControls`, `FreezeObjectEvents`, `PlayerFreeze`, `StopPlayerAvatar`) before invoking the callback.

## Game features behind the UI

| File | Role |
|---|---|
| `vita_extras.c/h` | QoL switches stored in `settings.txt`; `VitaExtras_Get` reads the raw option index for the Options screen while `VitaExtras_GetFast(FAST_EXTRA_*)` returns the O(1) runtime-mapped value (`FastValueOf`) read by game and renderer code |
| `vita_daynight.c/h` | Accelerated clock (1×–1000×) and day/night light |
| `vita_encounters.c/h` | Time-of-day land encounter tables for routes and selected cave floors |
| `vita_nuzlocke.c` | Nuzlocke rules and tracking |
| `src/follower_mon.c` | HGSS follower Pokémon (`assets/followers/`) |

Timed land encounters in the field and the PokéNav use the same rules. The field uses the live
clock and the PokéNav uses its selected phase. The navigator consumes each map's temporary
table before querying the next map. Surfing, fishing and Rock Smash use their original tables.
The added v0.6.0 slots let TIMED players find Surskit, Zangoose, Meditite,
Medicham and Dusclops in their specified routes and interiors. Species replacements
keep the original slot levels and weights.

Options > Modes exposes Fixed Seed (`fixed_seed`). The enabled option starts the main
RNG at zero in `AgbMain` on boot and soft reset. Its default follows the legacy build's
startup policy. New-game Trainer ID generation still uses `SeedRngAndSetTrainerId`.

Visible wild respawns in the Vita voxel view use outer margins around the player.
These margins reduce nearby arrivals. Camera position may still expose them.
VisibleRespawnTick shares sprite retry backoff with the materialization pass and
skips the tick when contact has already started a battle.

Wild Chase in Options > World is off by default. Some selects residents by identity.
Pursuit begins with a hop and sound, has a leash and an expiry, and uses the existing
movement and battle-contact paths. Control locks, map rebases, sprite release and
a disabled chase clear the pursuit. Terrain and Repel still use the field rules.

In PokéNav Encounters, Square and the Uncaught only chip toggle the regional list filter.
UiGame_Wild checks national Pokédex flags before filling the limited list, for the
selected map section, method, phase and rod. Opening PokéNav resets the filter to all.

Party EXP Share Balanced divides the full base award among eligible participants and half among
eligible reserves. Held Exp. Share adds no second award in Balanced. The existing OFF and ON
distribution rules still apply. The selected mode is latched once per defeated or caught opponent.
