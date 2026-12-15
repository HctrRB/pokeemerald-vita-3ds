/*
 * voxel_fly.h - The Fly cinematic in the voxel overworld: pure state machine, no SDK.
 *
 * Origin: derived from Emerald 3DS (3ds_port/src/voxel/voxel_fly.h, commit 8bba417,
 * CC BY-NC-SA 4.0, see NOTICE.md). Adapted for PS Vita's Core 1 (60 Hz) ownership.
 *
 * One swoop out, one swoop in. As the bird dives for the player the camera
 * draws in on them (DIVE); with the player aboard it leaves in a single
 * motion - out, up over the world with the cloud wisps streaming past, on up
 * into the deck, which closes over the picture (CLIMB). Inside the cloud
 * (CLOUD) the game flies off, fades, warps and builds the new map's world
 * unseen: the cloud is the load screen. Over the new map the camera comes
 * down out of the deck and settles onto the player's pose in one motion
 * (DESCEND), and the bird swoops in as it always did.
 */
#ifndef VOXEL_FLY_H
#define VOXEL_FLY_H

#include <stdbool.h>
#include <stdint.h>
#include "platform/voxel_fly_frame.h"

typedef enum
{
    VOXEL_FLY_IDLE = 0,
    VOXEL_FLY_DIVE,    /* the bird diving for the player, the camera waiting/drawing in */
    VOXEL_FLY_CLIMB,   /* the player aboard: out, up and into the deck */
    VOXEL_FLY_CLOUD,   /* inside: the game warps and the new world is built */
    VOXEL_FLY_DESCEND, /* the new map: down out of the deck onto the player's pose */
} VoxelFlyPhase;

typedef struct
{
    VoxelFlyPhase phase;
    uint32_t frame;    /* 60 Hz game frames into the phase */
    float dirX, dirZ;  /* unit direction of travel, world tiles (+X east, +Z south) */
    bool gone;         /* CLOUD: the old world has been seen to go (the warp) */
} VoxelFly;

void VoxelFly_Begin(VoxelFly *f, float dirX, float dirZ);
void VoxelFly_Cancel(VoxelFly *f);
bool VoxelFly_Active(const VoxelFly *f);
bool VoxelFly_Hovers(const VoxelFly *f);
bool VoxelFly_Busy(const VoxelFly *f);
void VoxelFly_Frame(const VoxelFly *f, VoxelFlyFrame *out);
void VoxelFly_Step(VoxelFly *f, bool fieldShown, bool fieldGone);

#endif /* VOXEL_FLY_H */
