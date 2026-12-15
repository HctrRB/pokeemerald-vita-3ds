/*
 * voxel_fly_game.c - Core 1 owner & Core 0 snapshot bridge for the 3D Fly cinematic.
 */
#include "voxel_fly_game.h"

#include "global.h"
#include <string.h>
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "palette.h"
#include "sprite.h"
#include "constants/event_object_movement.h"
#include "platform/port_assets.h"
#include "field_effect.h"
#include "overworld.h"
#include "region_map.h"
#include "constants/field_effects.h"
#include "constants/region_map_sections.h"
#include "platform.h"
#include "platform/game_frame.h"
#include "voxel_world.h"

/* Core 1 state */
static VoxelFly sFly;
static bool sFlyAsked;
static uint32_t sWarpVersion = 1u;
static uint32_t sFlyStartWarpVersion = 0u;

/* Core 0 -> Core 1 atomic feedback: last warpVersion drawn in 3D */
static volatile uint32_t sDrawnWarpVersion = 0u;

static bool VoxelFieldReady(void)
{
    return Platform_GetSetting(PLATFORM_SETTING_VOXEL_3D) != 0
        && VoxelWorld_FieldShownLive();   // Core 1: the game's own state
}

extern bool8 FollowerMon_FlyFrames(u32 slot, VoxelFlySky *sky);

static VoxelFlySky sSky;
static uint32_t sGeneration;

void Port_FlyPrepare(u32 slot)
{
    sSky.generation = 0;
    sSky.width = 0;
    if (VoxelFieldReady())
        FollowerMon_FlyFrames(slot, &sSky);
}

// Read the last seated pose before the warp can release the player sprite.
void Port_FlyMount(const struct Sprite *rider)
{
    if (!sSky.width || !rider->inUse)
        return;
    const struct ObjectEventGraphicsInfo *info =
        GetObjectEventGraphicsInfo(GetPlayerAvatarGraphicsIdByStateId(PLAYER_AVATAR_STATE_SURFING));
    if (!info || info->width != 32 || info->height != 32 || !info->anims || !info->images)
        return;
    const union AnimCmd *cmd = info->anims[ANIM_GET_ON_OFF_POKEMON_WEST];
    if (!cmd || cmd->type < 0)
        return;
    while (cmd[1].type >= 0)
        ++cmd;
    const struct SpriteFrameImage *image = &info->images[cmd->frame.imageValue];
    const u32 size = Port_GetSpriteFrameSize(image->data, image->size);
    if (size < sizeof(sSky.rider))
        return;
    const void *src = Port_ResolveSpriteFramePointer(image->data, sizeof(sSky.rider), image->offset);
    if (!src)
        return;
    memcpy(sSky.rider, src, sizeof(sSky.rider));
    memcpy(sSky.colors[1], &gPlttBufferUnfaded[OBJ_PLTT_ID(rider->oam.paletteNum)], 32);
    sSky.mirror = cmd->frame.hFlip;
    if (!++sGeneration)
        ++sGeneration;
    sSky.generation = sGeneration;
}

static void FlyDirection(float *dirX, float *dirZ)
{
    const struct MapHeader *to = GetDestinationWarpMapHeader();
    const u8 from = gMapHeader.regionMapSectionId;
    const u8 dest = (to != NULL) ? to->regionMapSectionId : MAPSEC_NONE;

    *dirX = 0.0f;
    *dirZ = -1.0f;
    if (from >= MAPSEC_NONE || dest >= MAPSEC_NONE)
        return;

    /* Region-map cells: x east, y south -> voxel world's +X and +Z. */
    *dirX = ((float)gRegionMapEntries[dest].x + (float)gRegionMapEntries[dest].width * 0.5f)
          - ((float)gRegionMapEntries[from].x + (float)gRegionMapEntries[from].width * 0.5f);
    *dirZ = ((float)gRegionMapEntries[dest].y + (float)gRegionMapEntries[dest].height * 0.5f)
          - ((float)gRegionMapEntries[from].y + (float)gRegionMapEntries[from].height * 0.5f);
}

void VoxelFlyGame_Capture(VoxelFlySnapshot *snapshot, VoxelFlySky *sky)
{
    sky->generation = 0;
    if (sSky.generation && sFly.phase == VOXEL_FLY_CLOUD && sFly.frame < FLY_LENGTH)
    {
        *sky = sSky;
        sky->tick = sFly.frame;
    }
    snapshot->active = VoxelFly_Active(&sFly);
    snapshot->warpVersion = sWarpVersion;
    VoxelFly_Frame(&sFly, &snapshot->frame);
}

bool8 Port_FlyHover(void)
{
    if (!FieldEffectActiveListContains(FLDEFF_USE_FLY)
     || FieldEffectActiveListContains(FLDEFF_FLY_IN))
        return FALSE;

    if (!sFlyAsked)
    {
        float dirX, dirZ;

        sFlyAsked = true;
        if (VoxelFly_Active(&sFly) || !VoxelFieldReady())
            return FALSE;

        FlyDirection(&dirX, &dirZ);
        sFlyStartWarpVersion = sWarpVersion;
        VoxelFly_Begin(&sFly, dirX, dirZ);
    }
    return VoxelFly_Hovers(&sFly) ? TRUE : FALSE;
}

bool8 Port_FlyBusy(void)
{
    return VoxelFly_Busy(&sFly) ? TRUE : FALSE;
}

void VoxelFlyGame_OnWarpLoaded(void)
{
    sWarpVersion++;
    if (sWarpVersion == 0u)
        sWarpVersion = 1u;
}

void VoxelFlyGame_Tick(void)
{
    if (!FieldEffectActiveListContains(FLDEFF_USE_FLY))
        sFlyAsked = false;

    if (VoxelFly_Active(&sFly))
    {
        const bool voxelEnabled = (Platform_GetSetting(PLATFORM_SETTING_VOXEL_3D) != 0);
        const bool voxelAvail = voxelEnabled && VoxelWorld_FieldShownLive();   // Core 1: the game's own state

        if (!voxelEnabled || (VoxelFly_Hovers(&sFly) && !voxelAvail))
        {
            VoxelFly_Cancel(&sFly);
        }
        else
        {
            const bool warped = (sWarpVersion != sFlyStartWarpVersion);
            const bool gone = warped || !voxelAvail;
            const uint32_t drawnWarp = __atomic_load_n(&sDrawnWarpVersion, __ATOMIC_ACQUIRE);
            const bool fieldShown = warped && voxelAvail && (drawnWarp == sWarpVersion);

            const bool cruising = sSky.generation && sFly.phase == VOXEL_FLY_CLOUD && sFly.frame < FLY_LENGTH;
            VoxelFly_Step(&sFly, fieldShown && !cruising, gone);
        }
    }
}

void VoxelFlyGame_OnReset(void)
{
    VoxelFly_Cancel(&sFly);
    sFlyAsked = false;
    sSky.generation = 0;
    sSky.width = 0;
    sWarpVersion = 1u;
    sFlyStartWarpVersion = 0u;
    __atomic_store_n(&sDrawnWarpVersion, 0u, __ATOMIC_RELEASE);
}

void VoxelFly_NotifyFrameDrawn(uint32_t warpVersion)
{
    if (warpVersion != 0u)
        __atomic_store_n(&sDrawnWarpVersion, warpVersion, __ATOMIC_RELEASE);
}
