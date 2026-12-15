"""Host checks for packed Fly sprites and cloud timing without a Vita GPU."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
VOXEL = ROOT / "src/platform/voxel"


def section(name, start, end):
    text = (VOXEL / name).read_text(encoding="utf-8")
    a = text.index(start)
    return text[a:text.index(end, a)]


def main():
    source = """
#include <assert.h>
#include <string.h>
#include "voxel_fly.h"
static VoxelFly sFly;
static VoxelFlySky sSky;
static uint32_t sWarpVersion;
"""
    source += section("voxel_renderer.c", "static uint32_t SkyTile(", "static void SkyQuad(")
    source += section("voxel_fly_game.c", "void VoxelFlyGame_Capture(", "bool8 Port_FlyHover(")
    source += """
static void advance(bool fieldShown, bool gone)
{
"""
    source += section("voxel_fly_game.c", "const bool cruising =", "\n        }")
    source += """
}
int main(void)
{
    static uint32_t pixels[128 * 128];
    VoxelFlySnapshot snap;
    VoxelFlySky out = {0};
    for (int w = 32; w <= 64; w *= 2) {
        uint8_t tiles[2048] = {0};
        uint16_t colors[16] = {0, 31, 31 << 5, 31 << 10};
        tiles[0] = 0x21;
        tiles[w * w / 2 - 1] = 0x30;
        tiles[32 * (w / 16)] = 1;
        memset(pixels, 0, sizeof(pixels));
        assert(SkyImage(pixels, tiles, colors, w, false) == 0);
        assert(pixels[0] == 0xff0000f8u && pixels[1] == 0xff00f800u);
        assert(pixels[2] == 0 && pixels[128 * (w - 1) + w - 1] == 0xfff80000u);
        memset(pixels, 0, sizeof(pixels));
        SkyImage(pixels, tiles, colors, w, true);
        assert(pixels[w - 1] == 0xff0000f8u && pixels[128 * (w - 1)] == 0xfff80000u);
    }
    for (int mode = 0; mode <= 2; ++mode) {
        VoxelFly_Begin(&sFly, 1, 0);
        sSky.generation = mode;
        sSky.width = 32;
        for (int i = 0; i < 200 && sFly.phase != VOXEL_FLY_CLOUD; ++i)
            advance(false, false);
        assert(sFly.phase == VOXEL_FLY_CLOUD);
        unsigned ticks = 0;
        while (sFly.phase == VOXEL_FLY_CLOUD && ticks < 600) {
            VoxelFlyGame_Capture(&snap, &out);
            assert(snap.frame.whiteout == 1.0f);
            assert(out.generation == (ticks < FLY_LENGTH ? (unsigned)mode : 0));
            if (out.generation)
                assert(out.tick == ticks && out.width == 32);
            advance(mode != 2, true);
            ++ticks;
        }
        if (mode == 2)
            assert(sFly.phase == VOXEL_FLY_IDLE);
        else {
            assert(sFly.phase == VOXEL_FLY_DESCEND);
            assert(mode ? ticks == FLY_LENGTH + 1 : ticks < FLY_ENTER);
        }
        VoxelFlyGame_Capture(&snap, &out);
        assert(!out.generation);
    }
    return 0;
}
"""
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "sky.exe"
        subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-Wall", "-Werror",
                        "-I", str(ROOT / "include"), "-I", str(VOXEL),
                        "-x", "c", "-", str(VOXEL / "voxel_fly.c"), "-lm", "-o", str(exe)],
                       input=source, text=True, check=True)
        subprocess.run([exe], check=True)
    print("Sky tiles, mirroring, frame ownership, flight duration, fallback and timeout passed.")


if __name__ == "__main__":
    main()
