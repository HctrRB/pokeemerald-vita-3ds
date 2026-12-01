#include "platform/port_assets.h"
#include "global.h"
#include "main.h"
#include "title_screen.h"

const uint8_t *Port_ResolveFontPointer(const void *const ptr)
{
    return (const uint8_t *)Port_ResolveAssetPointer(ptr);
}

const uint8_t *Port_ResolveTextPointer(const void *const ptr)
{
    return (const uint8_t *)Port_ResolveAssetPointer(ptr);
}

// GBA Link Cable / e-Reader multiboot programs are excluded from Vita builds.
// Return cleanly to the title screen if their menu triggers are reached.
void CB2_InitBerryFixProgram(void)
{
    SetMainCallback2(CB2_InitTitleScreen);
}

bool8 BerryFix_IsGbaFormatForUi(void)
{
    return FALSE;
}

void CreateEReaderTask(void)
{
    SetMainCallback2(CB2_InitTitleScreen);
}
