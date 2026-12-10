"""Host filesystem fixture for interrupted save replacement."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

PROBE = r"""
#include "platform/vita/vita_save_storage.h"
#include <assert.h>
#include <errno.h>
#include <string.h>

static unsigned renameCalls;
static unsigned failRenameMask;
static bool failReopen, published;

FILE *FixtureOpen(const char *path, const char *mode)
{
    if (failReopen && published && strcmp(path, "slot1.sav") == 0)
    {
        errno = EACCES;
        return NULL;
    }
    return fopen(path, mode);
}

int FixtureRename(const char *source, const char *destination)
{
    if (failRenameMask & (1u << ++renameCalls))
    {
        errno = EACCES;
        return -1;
    }
    const int status = rename(source, destination);
    if (status == 0 && strcmp(source, "slot1.sav.tmp") == 0)
        published = true;
    return status;
}

static bool ValidBackup(const uint8_t *image)
{
    return image[0] == 'V' && image[7] == '!';
}

static void WriteFile(const char *path, const void *bytes, size_t count)
{
    FILE *stream = fopen(path, "wb");
    assert(stream != NULL);
    assert(fwrite(bytes, 1, count, stream) == count);
    assert(fclose(stream) == 0);
}

static void AssertMissing(const char *path)
{
    FILE *stream = fopen(path, "rb");
    assert(stream == NULL && errno == ENOENT);
}

int main(void)
{
    struct VitaSaveStorage storage = {0};
    uint8_t image[8], erased[8];
    const uint8_t first[8] = {'V', 'A', '1', '2', '3', '4', '5', '!'};
    const uint8_t next[8] = {'V', 'B', '1', '2', '3', '4', '5', '!'};

    memset(erased, 0xFF, sizeof(erased));
    WriteFile("slot2.sav.bak", next, sizeof(next));
    WriteFile("slot1.sav.tmp", next, sizeof(next));
    assert(VitaSaveStorage_Load(&storage, "slot1.sav", image, sizeof(image), ValidBackup));
    assert(memcmp(image, erased, sizeof(image)) == 0);
    AssertMissing("slot1.sav");

    assert(VitaSaveStorage_Store(&storage, "slot1.sav", first, sizeof(first), false));
    assert(storage.source != NULL);
    renameCalls = 0;
    failRenameMask = 1u << 1;
    assert(!VitaSaveStorage_Store(&storage, "slot1.sav", next, sizeof(next), false));
    assert(VitaSaveStorage_Load(&storage, "slot1.sav", image, sizeof(image), ValidBackup));
    assert(memcmp(image, first, sizeof(first)) == 0);

    renameCalls = 0;
    failRenameMask = (1u << 2) | (1u << 3);
    assert(!VitaSaveStorage_Store(&storage, "slot1.sav", next, sizeof(next), false));
    AssertMissing("slot1.sav");
    assert(VitaSaveStorage_Load(&storage, "slot1.sav", image, sizeof(image), ValidBackup));
    assert(memcmp(image, first, sizeof(first)) == 0 && !storage.hasPrimary);
    AssertMissing("slot1.sav");

    renameCalls = failRenameMask = 0;
    assert(VitaSaveStorage_Store(&storage, "slot1.sav", next, sizeof(next), false));
    assert(VitaSaveStorage_Load(&storage, "slot1.sav", image, sizeof(image), ValidBackup));
    assert(memcmp(image, next, sizeof(next)) == 0);

    published = false;
    failReopen = true;
    assert(!VitaSaveStorage_Store(&storage, "slot1.sav", first, sizeof(first), false));
    assert(!storage.writable && published);
    failReopen = false;
    assert(VitaSaveStorage_Load(&storage, "slot1.sav", image, sizeof(image), ValidBackup));
    assert(memcmp(image, first, sizeof(first)) == 0);

    // Interrupted erase after retiring the previous primary and backup.
    renameCalls = 0;
    failRenameMask = 1u << 1;
    assert(!VitaSaveStorage_Store(&storage, "slot1.sav", erased, sizeof(erased), true));
    AssertMissing("slot1.sav.bak");
    assert(VitaSaveStorage_Load(&storage, "slot1.sav", image, sizeof(image), ValidBackup));
    assert(memcmp(image, erased, sizeof(image)) == 0);

    renameCalls = failRenameMask = 0;
    WriteFile("legacy.sav", first, 3);
    assert(VitaSaveStorage_Load(&storage, "legacy.sav", image, sizeof(image), ValidBackup));
    assert(memcmp(image, first, 3) == 0 && memcmp(image + 3, erased + 3, 5) == 0);

    WriteFile("extended.sav", "V012345!tail", 12);
    assert(VitaSaveStorage_Load(&storage, "extended.sav", image, sizeof(image), ValidBackup));
    assert(VitaSaveStorage_Store(&storage, "extended.sav", next, sizeof(next), false));
    assert(fseek(storage.source, 8, SEEK_SET) == 0);
    assert(fread(image, 1, 4, storage.source) == 4 && memcmp(image, "tail", 4) == 0);

    WriteFile("bad.sav.bak", "bad", 3);
    assert(!VitaSaveStorage_Load(&storage, "bad.sav", image, sizeof(image), ValidBackup));
    assert(!VitaSaveStorage_Store(&storage, "bad.sav", next, sizeof(next), false));
    AssertMissing("bad.sav");

    WriteFile("blocked.sav.bak", first, sizeof(first));
    assert(!VitaSaveStorage_Load(&storage, "blocked.sav", image, sizeof(image), ValidBackup));
    assert(!VitaSaveStorage_Store(&storage, "blocked.sav", next, sizeof(next), false));
    VitaSaveStorage_Close(&storage);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "probe.c"
        source.write_text(PROBE, encoding="utf-8")
        storage = work / "storage.o"
        probe = work / ("probe.exe" if os.name == "nt" else "probe")
        flags = [args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", "-I", ROOT / "src"]
        subprocess.run([
            *flags, "-Drename=FixtureRename", "-Dfopen=FixtureOpen", "-c",
            ROOT / "src/platform/vita/vita_save_storage.c", "-o", storage,
        ], check=True)
        subprocess.run([*flags, source, storage, "-o", probe], check=True)
        (work / "blocked.sav").mkdir()
        subprocess.run([probe], cwd=work, check=True)
    print("Save recovery: failed publication, reload, legacy data, erase and same-slot recovery passed.")


if __name__ == "__main__":
    main()

