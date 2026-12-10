"""Host fault injection for atomic atlas page publication."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

STUBS = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned GLuint;
typedef unsigned GLenum;
#define VOXEL_MAX_ATLAS_PAGES 2
#define VOXEL_ATLAS_W 3
#define VOXEL_ATLAS_H 2
#define VOXEL_ATLAS_SLOT 1
#define VOXEL_ATLAS_COLUMNS 3
#define VOXEL_ATLAS_PIXELS 6
#define VOXEL_METATILE_IDS 8
#define VOXEL_SLOT_PENDING 0xFFFE
#define VOXEL_SOLID_BASE 5
#define GL_NO_ERROR 0
#define GL_OUT_OF_MEMORY 1

typedef struct { uint32_t used; uint16_t slotOf[VOXEL_METATILE_IDS]; bool overflowed; } VoxelAtlasMap;
typedef struct { GLuint tex[2]; VoxelAtlasMap map; uint16_t linear[2][6]; uint32_t pageCount; } VoxelAtlasSlot;
typedef struct
{
    VoxelAtlasMap map;
    bool ok, extend, active;
    unsigned page;
    uint16_t *dest;
} VoxelAtlasJob;

static unsigned allocations, failAt, liveCandidateCount;
static GLenum nextError;
static bool retired[16];

static unsigned VoxelAtlas_PageCount(const VoxelAtlasMap *map)
{
    return (map->used + VOXEL_SOLID_BASE - 1) / VOXEL_SOLID_BASE;
}

static void glDeleteTextures(int count, const GLuint *tex)
{
    assert(count == 1 && !retired[*tex]);
    retired[*tex] = true;
    if (*tex >= 3)
        liveCandidateCount--;
}

static GLenum glGetError(void)
{
    const GLenum error = nextError;
    nextError = GL_NO_ERROR;
    return error;
}

static GLuint CreateRgba5551Texture(uint32_t w, uint32_t h, const void *pixels)
{
    assert(w == VOXEL_ATLAS_W && h == VOXEL_ATLAS_H && pixels != NULL);
    if (++allocations == failAt)
    {
        nextError = GL_OUT_OF_MEMORY;
        return 0;
    }
    liveCandidateCount++;
    return allocations + 2;
}

static bool VoxelAtlas_JobStep(VoxelAtlasJob *job, unsigned budget)
{
    (void)budget;
    for (unsigned i = 0; i < VOXEL_ATLAS_PIXELS; i++)
        job->dest[i] = 9 + job->page;
    return true;
}

static bool VoxelAtlas_JobNextPage(VoxelAtlasJob *job)
{
    return ++job->page < VoxelAtlas_PageCount(&job->map);
}

static void VoxelAtlas_JobCancel(VoxelAtlasJob *job) { job->active = false; }
static void VitaPerf_LogMemory(const char *label) { (void)label; }
"""

CASES = r"""
int main(void)
{
    VoxelAtlasSlot slot = {
        .tex = {1, 2}, .pageCount = 1, .map = {.used = 4, .slotOf = {1, 2, 3, 4}},
        .linear = {{17, 18, 19, 20, 21, 22}, {30, 31, 32, 33, 34, 35}},
    };
    const VoxelAtlasSlot before = slot;
    uint16_t scratch[6];
    VoxelAtlasJob job = {
        .map = {.used = 7, .slotOf = {1, 2, 3, 4, 5, 7, 8}},
        .ok = true, .extend = true, .active = true, .dest = scratch,
    };
    AtlasUpload upload = {0};

    failAt = 2;
    assert(ProcessAtlasJobPages(&slot, &job, &upload) == ATLAS_UPLOAD_DEFERRED);
    assert(memcmp(&before, &slot, sizeof(slot)) == 0);
    assert(!retired[1] && !retired[2] && liveCandidateCount == 1);
    DiscardAtlasUpload(&upload);
    assert(retired[3] && liveCandidateCount == 0);

    job.page = 0;
    job.active = true;
    assert(ProcessAtlasJobPages(&slot, &job, &upload) == ATLAS_UPLOAD_OK);
    assert(memcmp(&before, &slot, sizeof(slot)) == 0);
    PublishAtlasUpload(&upload, &slot, &job);
    assert(slot.pageCount == 2 && slot.map.used == 7 && slot.map.slotOf[5] == 7);
    assert(slot.tex[0] == 5 && slot.tex[1] == 6 && retired[1] && retired[2]);
    assert(slot.linear[0][0] == 17 && slot.linear[0][1] == 9 && slot.linear[0][2] == 9);
    assert(slot.linear[0][3] == 20 && slot.linear[0][4] == 21 && slot.linear[0][5] == 22);
    assert(slot.linear[1][0] == 10 && upload.tex[0] == 0 && upload.linear[0] == NULL);

    job.page = 0;
    job.active = true;
    assert(ProcessAtlasJobPages(&slot, &job, &upload) == ATLAS_UPLOAD_OK);
    assert(allocations == 4);
    DiscardAtlasUpload(&upload);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    renderer = (ROOT / "src/platform/voxel/voxel_renderer.c").read_text(encoding="utf-8")
    end = renderer.index("// Bind active atlas slot")
    start = renderer.rindex("typedef enum", 0, end)
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([STUBS, renderer[start:end], CASES]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", source, "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Atlas upload: second-page failure preserved UVs, textures and texels; retry published together.")


if __name__ == "__main__":
    main()

