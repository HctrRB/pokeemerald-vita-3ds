"""Host fixture for chunk publication before cache eviction."""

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
#include <stddef.h>

#define MAX_CHUNKS 3
#define VOXEL_ATLAS_SLOTS 2
#define CHUNK_SIZE 8
#define CHUNK_GRID_MASK_X 31
#define CHUNK_GRID_MASK_Y 31

typedef struct {
    bool valid, uncovered;
    int32_t chunkX, chunkY;
    uint32_t lastUsedFrame, hash, layoutKey;
    uint8_t usedAtlasMask;
    uint32_t atlasGen[VOXEL_ATLAS_SLOTS];
    uint32_t waitCoverageEpoch;
    uint8_t waitAtlasMask;
    uint32_t waitAtlasGen[VOXEL_ATLAS_SLOTS], waitAtlasExt[VOXEL_ATLAS_SLOTS];
} VoxelChunkSlot;

typedef struct { int32_t x0, y0; uint32_t layoutKey; } VoxelChunkJobInput;
typedef struct { uint8_t usedAtlasMask, uncoveredAtlasMask; } VoxelChunkJobOutput;

static VoxelChunkSlot sChunks[MAX_CHUNKS];
static VoxelChunkSlot *sChunkGrid[32][32];
typedef struct { bool valid; uint32_t generation, extension; } VoxelAtlasSlot;
typedef struct { uint32_t generation, extension, coverageEpoch; bool attempted; } AtlasExtensionAttempt;
static VoxelAtlasSlot sAtlasSlots[] = {{true, 4, 0}, {true, 7, 0}};
static AtlasExtensionAttempt sAtlasAttempts[VOXEL_ATLAS_SLOTS];
static uint32_t sAtlasCoverageEpoch;
static uint32_t sFrameCounter = 50;
static int32_t sChunkOriginX = 0, sChunkOriginY = 2;
static unsigned commits;
static bool overwrittenSlotWasValid;

static void CommitChunkJob(VoxelChunkSlot *slot, int32_t cx, int32_t cy, uint32_t hash,
                           const VoxelChunkJobInput *in, const VoxelChunkJobOutput *out,
                           const uint32_t *atlasGen, const uint32_t *atlasExt)
{
    (void)atlasGen;
    (void)atlasExt;
    commits++;
    overwrittenSlotWasValid = slot->valid;
    slot->valid = true;
    slot->chunkX = cx;
    slot->chunkY = cy;
    slot->hash = hash;
    slot->layoutKey = in->layoutKey;
    slot->uncovered = out->uncoveredAtlasMask != 0;
}
"""

CASES = r"""
int main(void)
{
    for (int i = 0; i < MAX_CHUNKS; i++)
    {
        sChunks[i] = (VoxelChunkSlot){
            .valid = true, .chunkX = i, .chunkY = 0, .hash = 10, .layoutKey = 11,
            .lastUsedFrame = 30 + i, .usedAtlasMask = 3, .atlasGen = {4, 7},
        };
        sChunkGrid[i][0] = &sChunks[i];
    }
    const VoxelChunkJobInput oldJob = {.x0 = 8, .y0 = 2, .layoutKey = 11};
    const VoxelChunkJobInput coldJob = {.x0 = 24, .y0 = 2, .layoutKey = 13};
    const VoxelChunkJobOutput pending = {.usedAtlasMask = 3, .uncoveredAtlasMask = 2};
    const VoxelChunkJobOutput complete = {.usedAtlasMask = 3};
    const uint32_t gen[] = {4, 7};
    const uint32_t expiredGen[] = {4, 6};

    assert(PublishChunkJob(&sChunks[1], 1, 0, 20, &oldJob, &pending, gen, NULL) == &sChunks[1]);
    assert(commits == 0 && sChunks[1].waitAtlasMask == 2 && sChunks[1].hash == 10);
    assert(!ChunkCoverageChanged(&sChunks[1]));
    assert(AtlasExtensionTry(&sAtlasSlots[1]));
    assert(!AtlasExtensionTry(&sAtlasSlots[1]));
    assert(AtlasExtensionTry(&sAtlasSlots[0]));
    assert(!ChunkCoverageChanged(&sChunks[1]));
    sAtlasSlots[0].extension++;
    assert(!ChunkCoverageChanged(&sChunks[1]));
    sAtlasSlots[1].extension++;
    assert(ChunkCoverageChanged(&sChunks[1]));
    assert(AtlasExtensionTry(&sAtlasSlots[1]));
    assert(!AtlasExtensionTry(&sAtlasSlots[1]));
    sAtlasCoverageEpoch++;
    assert(AtlasExtensionTry(&sAtlasSlots[1]));
    assert(PublishChunkJob(NULL, 3, 0, 20, &coldJob, &complete, expiredGen, NULL) == NULL);
    assert(PublishChunkJob(NULL, 3, 1, 20, &coldJob, &pending, gen, NULL) == NULL);
    assert(commits == 0 && sChunkGrid[0][0] == &sChunks[0] && sChunkGrid[3][0] == NULL);

    assert(PublishChunkJob(NULL, 3, 0, 20, &coldJob, &pending, gen, NULL) == &sChunks[0]);
    assert(commits == 1 && sChunks[0].uncovered && overwrittenSlotWasValid);
    assert(sChunkGrid[0][0] == NULL && sChunkGrid[3][0] == &sChunks[0]);

    assert(PublishChunkJob(&sChunks[1], 1, 0, 20, &oldJob, &complete, gen, NULL) == &sChunks[1]);
    assert(commits == 2 && !sChunks[1].uncovered && sChunks[1].hash == 20);
    sChunks[1].atlasGen[1] = 6;
    assert(PublishChunkJob(&sChunks[1], 1, 0, 25, &oldJob, &pending, gen, NULL) == &sChunks[1]);
    assert(commits == 3 && sChunks[1].uncovered && sChunks[1].hash == 25);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    renderer = (ROOT / "src/platform/voxel/voxel_renderer.c").read_text(encoding="utf-8")
    functions = [
        re.search(rf"^static \w+ \*?{name}\([^{{;]*\n\{{\n.*?^\}}", renderer, re.M | re.S)[0]
        for name in ("GetAvailableChunkSlot", "AtlasExtensionTry", "ChunkAtlasGenerationsCurrent",
                     "ChunkWaitForCoverage", "ChunkCoverageChanged", "PublishChunkJob")
    ]
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([STUBS, *functions, CASES]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", source, "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Chunk publication: full cache, resident retention, cold partial stale generation/rebase, and coverage retry passed.")


if __name__ == "__main__":
    main()

