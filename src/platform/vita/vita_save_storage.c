#include "platform/vita/vita_save_storage.h"

#include <errno.h>
#include <limits.h>
#include <string.h>

#define SAVE_PATH_CAPACITY 1032

enum SaveOpenResult
{
    SAVE_OPEN_OK,
    SAVE_OPEN_MISSING,
    SAVE_OPEN_ERROR,
};

static bool SidecarPath(char out[SAVE_PATH_CAPACITY], const char *path, const char *suffix)
{
    const int length = snprintf(out, SAVE_PATH_CAPACITY, "%s%s", path, suffix);
    return length >= 0 && length < SAVE_PATH_CAPACITY;
}

static enum SaveOpenResult OpenImage(const char *path, uint8_t *image, size_t size, FILE **source)
{
    FILE *const stream = fopen(path, "rb");
    if (stream == NULL)
        return errno == ENOENT ? SAVE_OPEN_MISSING : SAVE_OPEN_ERROR;

    long length;
    if (fseek(stream, 0, SEEK_END) != 0
        || (length = ftell(stream)) < 0
        || fseek(stream, 0, SEEK_SET) != 0)
    {
        fclose(stream);
        return SAVE_OPEN_ERROR;
    }

    const size_t count = (size_t)length < size ? (size_t)length : size;
    if (fread(image, 1, count, stream) != count || ferror(stream))
    {
        fclose(stream);
        return SAVE_OPEN_ERROR;
    }
    memset(image + count, 0xFF, size - count);
    *source = stream;
    return SAVE_OPEN_OK;
}

void VitaSaveStorage_Close(struct VitaSaveStorage *storage)
{
    if (storage->source != NULL)
        fclose(storage->source);
    *storage = (struct VitaSaveStorage){0};
}

bool VitaSaveStorage_Load(struct VitaSaveStorage *storage, const char *path, uint8_t *image,
                          size_t size, VitaSaveBackupValidator validBackup)
{
    char backup[SAVE_PATH_CAPACITY];
    VitaSaveStorage_Close(storage);
    if (!SidecarPath(backup, path, ".bak"))
        goto fail;

    const enum SaveOpenResult primaryResult = OpenImage(path, image, size, &storage->source);
    if (primaryResult == SAVE_OPEN_OK)
    {
        storage->hasPrimary = true;
    }
    else if (primaryResult == SAVE_OPEN_MISSING)
    {
        const enum SaveOpenResult backupResult = OpenImage(backup, image, size, &storage->source);
        if (backupResult == SAVE_OPEN_MISSING)
            memset(image, 0xFF, size);
        else if (backupResult == SAVE_OPEN_ERROR || !validBackup(image))
            goto fail;
    }
    else
    {
        goto fail;
    }

    // Only the primary and its previous committed version are eligible for recovery.
    storage->writable = true;
    return true;

fail:
    VitaSaveStorage_Close(storage);
    memset(image, 0xFF, size);
    return false;
}

static bool CopyLegacyTail(FILE *source, FILE *destination, size_t imageSize)
{
    unsigned char buffer[4096];
    if (source == NULL)
        return true;
    if (imageSize > LONG_MAX || fseek(source, (long)imageSize, SEEK_SET) != 0)
        return false;

    size_t count;
    do
    {
        count = fread(buffer, 1, sizeof(buffer), source);
        if (fwrite(buffer, 1, count, destination) != count)
            return false;
    } while (count == sizeof(buffer));
    return !ferror(source);
}

static bool StageImage(const char *path, FILE *source, const uint8_t *image, size_t size)
{
    FILE *const temporary = fopen(path, "wb");
    if (temporary == NULL)
        return false;

    const bool ready = fwrite(image, 1, size, temporary) == size
        && CopyLegacyTail(source, temporary, size)
        && fflush(temporary) == 0;
    const bool closed = fclose(temporary) == 0;
    return ready && closed;
}

static bool RemoveIfPresent(const char *path)
{
    return remove(path) == 0 || errno == ENOENT;
}

bool VitaSaveStorage_Store(struct VitaSaveStorage *storage, const char *path,
                           const uint8_t *image, size_t size, bool erase)
{
    char backup[SAVE_PATH_CAPACITY], temporary[SAVE_PATH_CAPACITY];
    if (!storage->writable || !SidecarPath(backup, path, ".bak") || !SidecarPath(temporary, path, ".tmp"))
        return false;

    if (!StageImage(temporary, erase ? NULL : storage->source, image, size))
        return false;
    const bool hadSource = storage->source != NULL;
    if (hadSource)
    {
        const bool closed = fclose(storage->source) == 0;
        storage->source = NULL;
        if (!closed)
        {
            storage->writable = false;
            return false;
        }
    }

    bool rotated = false;
    if (erase)
    {
        // Retire the backup while the previous primary still exists. Once the primary is
        // removed, an interruption must resolve to an empty slot.
        if (!RemoveIfPresent(backup) || !RemoveIfPresent(path))
            goto fail;
        storage->hasPrimary = false;
    }
    else if (storage->hasPrimary)
    {
        if (!RemoveIfPresent(backup) || rename(path, backup) != 0)
            goto fail;
        storage->hasPrimary = false;
        rotated = true;
    }

    if (rename(temporary, path) != 0)
    {
        if (rotated && rename(backup, path) == 0)
            storage->hasPrimary = true;
        goto fail;
    }

    storage->hasPrimary = true;
    storage->source = fopen(path, "rb");
    storage->writable = storage->source != NULL;
    return storage->writable;

fail:
    if (storage->hasPrimary)
        storage->source = fopen(path, "rb");
    else if (rotated || (hadSource && !erase))
        storage->source = fopen(backup, "rb");
    storage->writable = !hadSource || storage->source != NULL;
    return false;
}

