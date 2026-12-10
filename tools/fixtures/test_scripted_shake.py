"""Host fixture for ownership, reset and projection of a scripted field shake."""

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
#include <math.h>
#include <stdint.h>
#include <string.h>

typedef uint8_t u8;
typedef uint8_t bool8;
typedef uint32_t u32;
typedef int16_t s16;
typedef void (*TaskFunc)(u8);

#define PLATFORM_VITA 1
#define TRUE 1
#define FALSE 0
#define DISPLAY_HEIGHT 160
#define VOXEL_VIEW_REACH_MAX 40
#define VOXEL_VIEW_SLACK_TILES 2
#define VOXEL_VIEW_NEAR_MIN 0.1f
#define VOXEL_VIEW_NEAR_MAX 10.0f
#define VOXEL_VIEW_FAR_MARGIN 16.0f
#define VOXEL_VIEW_FAR_MIN 24.0f
#define VOXEL_VIEW_FAR_MAX 256.0f

static struct { TaskFunc func; bool8 isActive; } gTasks[2];
static u32 epoch;
static u32 GameFrame_CaptureMapEpoch(void) { return epoch; }
static s16 sHorizontalCameraPan, sVerticalCameraPan;
static bool8 sBikeCameraPanFlag;
static void (*sFieldCameraPanningCallback)(void);
static void CameraPanningCB_PanAhead(void) {}
static void Shake(u8 id) { (void)id; }
static void ReusedTask(u8 id) { (void)id; }

static struct { float x,y,z,targetX,targetY,targetZ,fov,ground; } sCamera;
static struct { float proj[16],view[16],mvp[16],zNear,zFar,minX,maxX,minZ,maxZ,yMin,yMax; } sViewState;
static const float *frustumMatrix;
static float VoxelBuildings_MaxTop(void) { return 4.0f; }
static float Voxel_ClampF(float x, float lo, float hi) { return fminf(hi, fmaxf(lo, x)); }
static void Matrix4_Multiply(float *dst, const float *left, const float *right)
{
    for (int col = 0; col < 4; col++)
        for (int row = 0; row < 4; row++)
        {
            dst[col * 4 + row] = 0;
            for (int k = 0; k < 4; k++)
                dst[col * 4 + row] += left[k * 4 + row] * right[col * 4 + k];
        }
}
static void ExtractFrustumPlanes(const float *mvp) { frustumMatrix = mvp; }
"""

CASES = r"""
static void ExpectCapture(s16 wantX, s16 wantY)
{
    s16 x = 999, y = 999;
    FieldCamera_CaptureScriptedShake(epoch, &x, &y);
    assert(x == wantX && y == wantY);
}

int main(void)
{
    gTasks[0].isActive = true;
    gTasks[0].func = Shake;
    SetCameraPanningCallback(NULL);
    SetCameraPanning(8, 0);
    ExpectCapture(0, 0);
    FieldCamera_BeginScriptedShake(0);
    ExpectCapture(0, 0);
    FieldCamera_SetScriptedShake(0, -4, 3);
    ExpectCapture(-4, 3);
    assert(sHorizontalCameraPan == -4 && sVerticalCameraPan == 35);
    FieldCamera_SetScriptedShake(0, 4, -3);
    ExpectCapture(4, -3);
    InstallCameraPanAheadCallback();
    ExpectCapture(0, 0);
    FieldCamera_SetScriptedShake(0, -4, 3);
    gTasks[0].isActive = false;
    ExpectCapture(0, 0);
    gTasks[0].isActive = true;
    gTasks[0].func = ReusedTask;
    ExpectCapture(0, 0);
    gTasks[0].func = Shake;
    epoch++;
    FieldCamera_SetScriptedShake(0, 4, -3);
    ExpectCapture(0, 0);
    FieldCamera_BeginScriptedShake(0);
    FieldCamera_SetScriptedShake(0, 4, -3);
    ExpectCapture(4, -3);

    sCamera.y = 25.0f;
    sCamera.z = 10.0f;
    sCamera.fov = 30.0f;
    ComputeViewAndFrustum(0, 0);
    const float baseMinX = sViewState.minX;
    ComputeViewAndFrustum(4, 3);
    assert(fabsf(sViewState.mvp[12] / sViewState.mvp[15] * (960.0f / 544.0f) * 80 + 4) < 0.001f);
    assert(fabsf(sViewState.mvp[13] / sViewState.mvp[15] * 80 - 3) < 0.001f);
    assert(frustumMatrix == sViewState.mvp);
    assert(sViewState.minX > baseMinX);
    assert(sCamera.targetX == 0 && sCamera.targetZ == 0);
    ComputeViewAndFrustum(0, 0);
    assert(sViewState.minX == baseMinX);
    return 0;
}
"""


def function(text, name):
    return re.search(rf"^(?:static )?\w+ {name}\([^\n]*\)\n\{{\n.*?^\}}", text, re.M | re.S)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    field = (ROOT / "src/field_camera.c").read_text(encoding="utf-8")
    renderer = (ROOT / "src/platform/voxel/voxel_renderer.c").read_text(encoding="utf-8")
    state = re.search(r"^static struct ScriptedShake\n\{.*?^\} sScriptedShake;", field, re.M | re.S)[0]
    fragments = [function(field, name) for name in (
        "SetCameraPanningCallback", "SetCameraPanning", "FieldCamera_BeginScriptedShake",
        "FieldCamera_SetScriptedShake", "FieldCamera_CaptureScriptedShake", "InstallCameraPanAheadCallback",
    )]
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([
            STUBS, state, *fragments, function(renderer, "ComputeViewAndFrustum"), CASES,
        ]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", source, "-lm", "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Scripted shake: signed capture, task lifetime, map epoch and coherent projection passed.")


if __name__ == "__main__":
    main()

