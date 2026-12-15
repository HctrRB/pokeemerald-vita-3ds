"""Verify captured precipitation and projected particle area without a GPU."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
VOXEL = ROOT / "src/platform/voxel"


def main():
    world = (VOXEL / "voxel_world.c").read_text(encoding="utf-8")
    renderer = (VOXEL / "voxel_renderer.c").read_text(encoding="utf-8")
    capture = world[world.index("static float WeatherAmountLive(void)\n{"):]
    capture = capture[:capture.index("\n}") + 2]
    basis = renderer[renderer.index("    const float pitch = sCamera.pitch", renderer.index("static void DrawWeather(")):]
    basis = basis[:basis.index("    const VitaDayNightLight")]
    source = """
#include <assert.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include "constants/weather.h"
typedef uint8_t u8;
#define MAX_RAIN_SPRITES 24
static struct {
    int currWeather, nextWeather, curRainSpriteIndex, targetSnowflakeSpriteCount;
    int snowflakeSpriteCount, ashSpritesCreated, sandstormSpritesCreated, currBlendEVA;
} state, *gWeatherPtr = &state;
#define GetCurrentWeather() state.currWeather
#define IsWeatherChangeComplete() 1
""" + capture + """
static void check(float pitchDeg, float yawDeg, bool flake, float x, float y, float z)
{
    struct {float pitch, yaw;} sCamera = {pitchDeg, yawDeg};
    struct {float vx,vy,vz,length,width;bool flake;} effect = {x,y,z,1,1,flake}, *kind = &effect;
    bool useHd2dAtlas = false;
""" + basis + """
    const float nx = sy*cp, ny = sp, nz = cy*cp;
    assert(fabsf(nx*alongX+ny*alongY+nz*alongZ) < 0.0001f);
    assert(fabsf(nx*acrossX+ny*acrossY+nz*acrossZ) < 0.0001f);
    const float area = nx*(acrossY*alongZ-acrossZ*alongY)
        + ny*(acrossZ*alongX-acrossX*alongZ) + nz*(acrossX*alongY-acrossY*alongX);
    assert(fabsf(area-1) < 0.0001f);
}
int main(void)
{
    const int effects[] = {WEATHER_RAIN, WEATHER_RAIN_THUNDERSTORM, WEATHER_DOWNPOUR,
        WEATHER_SNOW, WEATHER_VOLCANIC_ASH, WEATHER_SANDSTORM, WEATHER_SUNNY, WEATHER_FOG_HORIZONTAL};
    const int expected[] = {10,16,24,24,24,24,0,0};
    for (int i=0; i<8; i++) {
        state.currWeather = state.nextWeather = effects[i];
        assert(fabsf(WeatherAmountLive()*24-expected[i]) < 0.001f);
        state.nextWeather = WEATHER_NONE;
        assert(WeatherAmountLive()==0);
    }
    for (int pitch=0; pitch<=90; pitch+=5)
        for (int yaw=-180; yaw<180; yaw+=15) {
            check(pitch,yaw,true,0,0,0);
            check(pitch,yaw,false,-2.2f,-15,0.6f);
            check(pitch,yaw,false,-14,-1.3f,4);
        }
}
"""
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "weather.c"
        path.write_text(source, encoding="utf-8")
        exe = path.with_suffix(".exe")
        subprocess.run([os.environ.get("CC", "cc"), "-std=c99", "-I", ROOT / "include",
                        path, "-lm", "-o", exe], check=True)
        subprocess.run([exe], check=True)
    print("Weather capture, transition and 1368 camera projection checks passed.")


if __name__ == "__main__":
    main()
