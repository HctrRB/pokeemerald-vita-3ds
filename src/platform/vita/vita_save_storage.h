#ifndef GUARD_VITA_SAVE_STORAGE_H
#define GUARD_VITA_SAVE_STORAGE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

struct VitaSaveStorage
{
    FILE *source;
    bool writable;
    bool hasPrimary;
};

typedef bool (*VitaSaveBackupValidator)(const uint8_t *image);

bool VitaSaveStorage_Load(struct VitaSaveStorage *storage, const char *path, uint8_t *image,
                          size_t size, VitaSaveBackupValidator validBackup);
bool VitaSaveStorage_Store(struct VitaSaveStorage *storage, const char *path,
                           const uint8_t *image, size_t size, bool erase);
void VitaSaveStorage_Close(struct VitaSaveStorage *storage);

#endif

