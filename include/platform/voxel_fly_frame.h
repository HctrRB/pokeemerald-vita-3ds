#ifndef GUARD_PLATFORM_VOXEL_FLY_FRAME_H
#define GUARD_PLATFORM_VOXEL_FLY_FRAME_H

#include <stdbool.h>
#include <stdint.h>

/* What this frame draws, 0..1 unless said. */
typedef struct
{
    float lift;     /* how far the camera is from the player's pose to the high
                     * one; below 0 it is drawn in closer than the pose (the dive) */
    float rise;     /* ... and beyond the high pose, straight up into the deck */
    float whiteout; /* the cloud cover over the whole picture */
    float wisps;    /* the strength of the wisp sheets in the scene */
    float dirX, dirZ;
    bool oldMap;    /* the camera leads towards the destination (old map) or
                     * trails behind the player (new map) */
    bool noFade;    /* the world ignores the palette fade (the closing cloud and the
                     * new map's black fade-in play under the cloud cover) */
} VoxelFlyFrame;

typedef struct
{
    bool active;
    uint32_t warpVersion;
    VoxelFlyFrame frame;
} VoxelFlySnapshot;

#endif
