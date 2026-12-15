/* Core 1 owns the 60 Hz Fly sequence. Core 0 reads it from the pinned GameFrame. */
#ifndef VOXEL_FLY_GAME_H
#define VOXEL_FLY_GAME_H

#include <stdbool.h>
#include <stdint.h>
#include "voxel_fly.h"

/* Core 1: called from LoadMapFromWarp() whenever a warp loads a map (including same-map warps). */
void VoxelFlyGame_OnWarpLoaded(void);

/* Core 1: called once per 60 Hz game tick (right before GameFrame_CaptureAndPublish). */
void VoxelFlyGame_Tick(void);

/* Core 1 (during the soft-reset barrier): clears the live Fly state. */
void VoxelFlyGame_OnReset(void);

/* Core 0: called after VoxelRenderer_RenderFrame draws a 3D frame for `warpVersion`. */
void VoxelFly_NotifyFrameDrawn(uint32_t warpVersion);

#endif /* VOXEL_FLY_GAME_H */
