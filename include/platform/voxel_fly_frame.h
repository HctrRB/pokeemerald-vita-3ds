#ifndef GUARD_PLATFORM_VOXEL_FLY_FRAME_H
#define GUARD_PLATFORM_VOXEL_FLY_FRAME_H

#include <stdbool.h>
#include <stdint.h>

// The three 60 Hz intervals follow Emerald 3DS v0.6.0's sky transition.
enum { FLY_ENTER = 32, FLY_CRUISE = 150, FLY_EXIT = 34, FLY_LENGTH = FLY_ENTER + FLY_CRUISE + FLY_EXIT };

typedef struct
{
    uint32_t generation;
    uint16_t tick;
    uint8_t width;
    bool mirror;
    uint16_t colors[2][16];
    uint8_t birdCount;
    uint16_t birdColors[2][16];
    uint8_t birds[2][1024]; // two 32x32 frames per visitor
    uint8_t rider[512];
    uint8_t mount[4096]; // two consecutive GBA 4bpp frames, up to 64x64
} VoxelFlySky;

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
