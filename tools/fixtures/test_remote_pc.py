"""Host fixture for transactional remote PC navigation and naming dispatch."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

STUBS = r"""
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

#define UI_NAV_DEPTH 2
#define MODE_MOVE 2
#define MODE_ITEMS 3
#define ITEM_NONE 0
#define PALETTES_ALL 0
#define RGB_BLACK 0
#define NAMING_SCREEN_BOX 0

typedef struct { void (*enter)(void); } UiScreen;
static const UiScreen *sStack[UI_NAV_DEPTH];
static int sDepth;
static uint8_t sMode;
static bool sRemote, open, enabled = true, eligible = true, sHolding;
static unsigned sHeldItem, physicalCleanup, entries;
static bool gUiVoxelFrame = true;
static struct { void (*callback2)(void); } gMain;
static struct { bool active; } gPaletteFade;
static void (*gFieldCallback)(void);
static void (*namingCallback)(void);
static void (*pcClose)(void);
static unsigned reopen, physicalReturn;

static void CB2_Overworld(void) {}
static void CB2_ReturnToField(void) {}
static void PokeStorage_FieldReturnAfterNamingForUi(void) {}
static void PokeStorage_ReturnToPcMenuForUi(void) { physicalReturn++; }
static void BlendPalettes(int mask, int amount, int color) { (void)mask; (void)amount; (void)color; }
static void CleanupOverworldWindowsAndTilemaps(void) { physicalCleanup++; }
static int Box(void) { return 1; }
static uint8_t *GetBoxNamePtr(int box) { (void)box; return NULL; }
static void DoNamingScreen(int type, uint8_t *name, int species, int gender, int pid, void (*after)(void))
{ (void)type; (void)name; (void)species; (void)gender; (void)pid; namingCallback = after; }
static void UiCore_ReopenAfterField(void (*after)(void)) { assert(after == NULL); reopen++; }
static int VitaExtras_Get(const char *key) { assert(strcmp(key, "remote_pc") == 0); return eligible; }
static int UiGame_PartyCount(void) { return 1; }
static bool Ui_IsEnabled(void) { return enabled; }
static bool Ui_IsOpen(void) { return open; }
static void EnterTop(void)
{
    assert(sStack[sDepth - 1]->enter != NULL);
    sStack[sDepth - 1]->enter();
}
static void PcEnter(void)
{
    if (open)
        assert(sRemote && sMode == MODE_MOVE);
    else
        assert(!sRemote && sMode == MODE_ITEMS);
    entries++;
}
static const UiScreen gUiPcScreen = {PcEnter};
static void UiCore_OpenFromScript(const UiScreen *screen, void (*after)(void))
{ pcClose = after; screen->enter(); }
"""

CASES = r"""
int main(void)
{
    open = true;
    gMain.callback2 = CB2_Overworld;
    sMode = MODE_ITEMS;
    sDepth = UI_NAV_DEPTH;
    assert(!UiPc_OpenFromHub() && sDepth == UI_NAV_DEPTH && !sRemote && sMode == MODE_ITEMS && entries == 0);

    sDepth = 1;
    gPaletteFade.active = true;
    assert(!UiPc_OpenFromHub() && sDepth == 1 && !sRemote);
    gPaletteFade.active = false;
    eligible = false;
    assert(!UiPc_OpenFromHub() && sDepth == 1 && !sRemote);
    eligible = true;
    assert(UiPc_OpenFromHub() && sDepth == UI_NAV_DEPTH && entries == 1);

    sHolding = true;
    assert(!UiPc_CanClose());
    sHolding = false;
    sHeldItem = 1;
    assert(!UiPc_CanClose());
    sHeldItem = ITEM_NONE;
    assert(UiPc_CanClose());

    StartBoxNaming();
    assert(namingCallback == ReturnToRemoteBoxes && physicalCleanup == 0 && gFieldCallback == NULL);
    namingCallback();
    assert(reopen == 1);

    open = false;
    assert(Ui_OpenPc(MODE_ITEMS) && !sRemote && sMode == MODE_ITEMS && entries == 2);
    StartBoxNaming();
    assert(namingCallback == CB2_ReturnToField && physicalCleanup == 1);
    assert(gFieldCallback == PokeStorage_FieldReturnAfterNamingForUi);
    pcClose();
    assert(physicalReturn == 1);
    return 0;
}
"""


def function(text, name):
    return re.search(rf"^(?:static )?\w+ {name}\([^\n]*\)\n\{{\n.*?^\}}", text, re.M | re.S)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    ui = ROOT / "src/platform/ui"
    core = (ui / "ui_core.c").read_text(encoding="utf-8")
    pc = (ui / "ui_scr_pc.c").read_text(encoding="utf-8")
    fragments = [function(core, "UiNav_PushPrepared"), *(function(pc, name) for name in (
        "AfterClose", "ReturnToRemoteBoxes", "StartBoxNaming", "Ui_OpenPc",
        "UiPc_CanOpenFromHub", "PrepareRemotePc", "UiPc_OpenFromHub", "UiPc_CanClose",
    ))]
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([STUBS, *fragments, CASES]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", source, "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Remote PC: full stack rejection, preparation before enter, held contents and both naming routes passed.")


if __name__ == "__main__":
    main()

