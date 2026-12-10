import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import { inspectRomFile, readPayloadManifest, ROM_SIZE } from "../../web/js/rom-check.js";

const directory = process.argv[2];
const { sha1, trimmedSize } = JSON.parse(await readFile(join(directory, "metadata.json"), "utf8"));

class RangeOnlyFile extends File {
  slices = [];

  async arrayBuffer() {
    throw new Error("ZIP acquisition must use bounded slices");
  }

  slice(start, end, type) {
    this.slices.push(end - start);
    return super.slice(start, end, type);
  }
}

for (const name of ["valid.zip", "stored.zip"]) {
  const file = new RangeOnlyFile([await readFile(join(directory, name))], name);
  const result = await inspectRomFile(file, [sha1]);
  assert.equal(result.ok, true, name);
  assert.equal(result.normalizedBytes.byteLength, ROM_SIZE);
  assert.equal(result.normalizedBytes[trimmedSize], 0xff);
  assert.equal(result.sha1, sha1);
  assert.equal(file.slices.length, 4);
}

for (const [name, code] of Object.entries({
  "multiple.zip": "rom_zip_contents",
  "encrypted.zip": "rom_unreadable",
  "truncated.zip": "rom_unreadable",
  "oversized.zip": "rom_too_large",
  "excess.zip": "rom_unreadable",
  "bad-stored.zip": "rom_unreadable",
  "invalid-deflate.zip": "rom_unreadable",
})) {
  const file = new RangeOnlyFile([await readFile(join(directory, name))], name);
  assert.equal((await inspectRomFile(file, [sha1])).code, code, name);
}

const oversized = new RangeOnlyFile([new Uint8Array(ROM_SIZE + 1)], "dump.gba");
assert.equal((await inspectRomFile(oversized, [sha1])).code, "rom_too_large");
assert.equal(oversized.slices.length, 0);
const largeContainer = await readFile(join(directory, "large-container.zip"));
assert.equal((await readPayloadManifest(largeContainer)).kind, "emeraldvita-web-payload");
await assert.rejects(readPayloadManifest(await readFile(join(directory, "large-manifest.zip"))));
console.log("ROM preflight and payload manifest fixtures passed using native Web APIs.");

