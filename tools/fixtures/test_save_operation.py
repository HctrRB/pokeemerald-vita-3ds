"""Host fault injection for save operation ownership and caller status."""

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
#include <stdint.h>

typedef uint8_t u8;
typedef uint32_t u32;
typedef int32_t s32;
typedef uint8_t bool8;
#define PORTABLE 1
#define TRUE 1
#define FALSE 0
#define SAVE_NORMAL 0
#define SAVE_OVERWRITE_DIFFERENT_FILE 1
#define SAVE_STATUS_OK 1
#define SAVE_STATUS_HOST_ERROR 0xFE
#define SAVE_STATUS_ERROR 0xFF
#define GAME_STAT_SAVED_GAME 0
#define PLATFORM_SETTING_SAVE_FILE 0
#define SECTOR_ID_TRAINER_HILL 30
#define SECTOR_ID_RECORDED_BATTLE 31
#define SPECIAL_SECTOR_SENTINEL 0x1234
#define SECTOR_COUNTER_OFFSET 24
#define TEXT_WIN_ID 0
#define CLOCK_RUNNING 0
#define PIXEL_FILL(n) (n)
#define FONT_NORMAL 0
#define COPYWIN_GFX 0
#define A_BUTTON 1
#define B_BUTTON 2
#define JOY_NEW(flags) (flags)

static u8 gFlashMemoryPresent = TRUE;
static u32 gSaveAttemptStatus, gDamagedSaveSectors;
static bool gDifferentSaveFile, failHost;
static u32 writes, repairCalls, nuzlockeCalls, eraseCalls, emulatedRepairSteps;
static u8 sSaveFailedType, sWindowIds[1], sClockInfo[1];
static void (*gGameContinueCallback)(void);
static struct { void (*func)(u8); } gTasks[1];
static struct { u8 data[48]; u32 alignment; } gSaveDataBuffer;
static const u8 gText_BackupMemoryDamaged[] = "sector failure";
static const u8 gText_CheckCompleted[] = "checked";
static const u8 gText_SaveFailedCheckingBackup[] = "repairing";
static const u8 gText_SaveFailed[] = "host failure";
static const u8 gText_SaveCompleteGameCannotContinue[] = "repaired";
static const u8 gText_SaveCompletePressA[] = "repaired, press A";
static const u8 *lastMessage;

static bool8 Platform_StoreSaveFile(void) { writes++; return !failHost; }
static bool8 Platform_StoreErasedSaveFile(void) { return Platform_StoreSaveFile(); }
static void HandleSavingData(u8 type)
{
    (void)type;
    if (emulatedRepairSteps != 0 && --emulatedRepairSteps == 0)
        gDamagedSaveSectors = 0;
}
static void DoSaveFailedScreen(u8 type) { (void)type; repairCalls++; }
static void IncrementGameStat(int n) { (void)n; }
static s32 Platform_GetSetting(int n) { (void)n; return 0; }
static void VitaNuzlocke_SaveForSlot(s32 slot) { (void)slot; nuzlockeCalls++; }
static void ClearSaveData(void) { eraseCalls++; }
static int ProgramFlashSector_DUMMY(u8 sector, void *data) { (void)sector; (void)data; return 0; }
static int WipeSectors(u32 sectors) { assert(sectors); return 0; }
static void FillWindowPixelBuffer(int win, int fill) { (void)win; (void)fill; }
static void SaveFailedScreenTextPrint(const u8 *text, int x, int y)
{ (void)x; (void)y; lastMessage = text; }
static void AddTextPrinterParameterized(int window, int font, const u8 *text, int x, int y,
                                        int delay, void *callback)
{ (void)window; (void)font; (void)x; (void)y; (void)delay; (void)callback; lastMessage = text; }
static void CopyWindowToVram(int window, int mode) { (void)window; (void)mode; }
static void DestroyTask(u8 task) { (void)task; }
static void SetMainCallback2(void (*callback)(void)) { (void)callback; }
static void CB2_GameplayCannotBeContinued(void) {}
static void CB2_FadeAndReturnToTitleScreen(void) {}
static void CB2_FadeAndDoReset(void) {}
"""

CASES = r"""
int main(void)
{
    u8 special[SECTOR_COUNTER_OFFSET] = {0};

    gDifferentSaveFile = true;
    failHost = true;
    assert(!UiGame_Save() && writes == 1 && nuzlockeCalls == 0 && gDifferentSaveFile);
    assert(gSaveAttemptStatus == SAVE_STATUS_HOST_ERROR && repairCalls == 0 && gDamagedSaveSectors == 0);
    failHost = false;
    assert(UiGame_Save() && writes == 2 && nuzlockeCalls == 1 && !gDifferentSaveFile);

    gDamagedSaveSectors = 1;
    assert(TrySavingData(SAVE_NORMAL) == SAVE_STATUS_ERROR && writes == 2 && repairCalls == 1);
    emulatedRepairSteps = 3;
    CB2_WipeSave();
    assert(writes == 3 && lastMessage == gText_SaveCompleteGameCannotContinue);
    gDamagedSaveSectors = 1;
    emulatedRepairSteps = 1;
    failHost = true;
    CB2_WipeSave();
    assert(writes == 4 && lastMessage == gText_SaveFailed && repairCalls == 1);

    Task_ClearSaveData(0);
    assert(eraseCalls == 1 && writes == 5 && lastMessage == gText_SaveFailed);
    assert(gTasks[0].func == Task_ClearSaveDataError);
    failHost = false;
    Task_ClearSaveData(0);
    assert(eraseCalls == 2 && writes == 6);

    assert(TryWriteSpecialSaveSector(SECTOR_ID_RECORDED_BATTLE, special) == SAVE_STATUS_OK);
    failHost = true;
    assert(TryWriteSpecialSaveSector(SECTOR_ID_TRAINER_HILL, special) == SAVE_STATUS_HOST_ERROR);
    assert(writes == 8);
    return 0;
}
"""


def function(path, name):
    text = (ROOT / path).read_text(encoding="utf-8")
    return re.search(rf"^(?:static )?\w+ {name}\([^\n]*\)\n\{{\n.*?^\}}", text, re.M | re.S)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    for name in ("HandleSavingData", "TrySavingData", "TryWriteSpecialSaveSector"):
        expected = 0 if name == "HandleSavingData" else 1
        assert function("src/save.c", name).count("Platform_StoreSaveFile()") == expected
    game = [
        function("src/save.c", "TrySavingData"),
        function("src/save.c", "TryWriteSpecialSaveSector"),
        function("src/platform/ui/ui_game.c", "UiGame_Save"),
        function("src/save_failed_screen.c", "CB2_WipeSave"),
        function("src/clear_save_data_screen.c", "Task_ClearSaveDataError"),
        function("src/clear_save_data_screen.c", "Task_ClearSaveData"),
    ]
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([STUBS, *game, CASES]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", source, "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Save operations: one host write, separate sector and host failures, Nuzlocke success gate passed.")


if __name__ == "__main__":
    main()

