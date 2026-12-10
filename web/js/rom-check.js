/**
 * Fast client-side Pokémon Emerald GBA ROM validator (.gba / .zip).
 * Matches builder/pokeemerald_vita_builder/rom.py byte-for-byte (including
 * 0xFF normalization of trimmed dumps) using native Web Crypto SHA-1.
 */

export const ROM_SIZE = 16 * 1024 * 1024;

export const ROM_PROFILES = Object.freeze({
  BPEE: "f3ae088181bf583e55daf962a92bb46f4f1d07b7",
  BPES: "fe1558a3dcb0360ab558969e09b690888b846dd9",
  BPEF: "ca666651374d89ca439007bed54d839eb7bd14d0",
  BPEI: "1692db322400c3141c5de2db38469913ceb1f4d4"
});

export const KNOWN_CODES = Object.freeze({
  BPEE: "Pokémon Emerald (USA, Europe)",
  BPEJ: "Pokémon Emerald (Japan)",
  BPES: "Pokémon Edición Esmeralda (Spain)",
  BPED: "Pokémon Emerald (Germany)",
  BPEF: "Pokémon Emerald (France)",
  BPEI: "Pokémon Emerald (Italy)",
  AXVE: "Pokémon Ruby",
  AXVJ: "Pokémon Ruby (Japan)",
  AXVS: "Pokémon Ruby (Spain)",
  AXVD: "Pokémon Ruby (Germany)",
  AXVF: "Pokémon Ruby (France)",
  AXVI: "Pokémon Ruby (Italy)",
  AXPE: "Pokémon Sapphire",
  AXPJ: "Pokémon Sapphire (Japan)",
  AXPS: "Pokémon Sapphire (Spain)",
  AXPD: "Pokémon Sapphire (Germany)",
  AXPF: "Pokémon Sapphire (France)",
  AXPI: "Pokémon Sapphire (Italy)",
  BPRE: "Pokémon FireRed",
  BPRJ: "Pokémon FireRed (Japan)",
  BPRS: "Pokémon FireRed (Spain)",
  BPRD: "Pokémon FireRed (Germany)",
  BPRF: "Pokémon FireRed (France)",
  BPRI: "Pokémon FireRed (Italy)",
  BPGE: "Pokémon LeafGreen",
  BPGJ: "Pokémon LeafGreen (Japan)",
  BPGS: "Pokémon LeafGreen (Spain)",
  BPGD: "Pokémon LeafGreen (Germany)",
  BPGF: "Pokémon LeafGreen (France)",
  BPGI: "Pokémon LeafGreen (Italy)"
});

const ZIP_EOCD_SIG = 0x06054b50;
const ZIP_CEN_SIG = 0x02014b50;
const ZIP_LOC_SIG = 0x04034b50;

function toHex(buffer) {
  const bytes = new Uint8Array(buffer);
  let out = "";
  for (let i = 0; i < bytes.length; i += 1) {
    out += bytes[i].toString(16).padStart(2, "0");
  }
  return out;
}

function readAscii(bytes, start, end) {
  let out = "";
  for (let i = start; i < end && i < bytes.length; i += 1) {
    const b = bytes[i];
    if (b === 0) {
      break;
    }
    out += b >= 0x20 && b <= 0x7e ? String.fromCharCode(b) : "?";
  }
  return out;
}

const ZIP_END_SIZE = 22;
const ZIP_TAIL_LIMIT = ZIP_END_SIZE + 65535;
const ZIP_DIRECTORY_LIMIT = 8 * 1024 * 1024;
const ZIP_DEFLATE_OVERHEAD_LIMIT = 64 * 1024;
const PAYLOAD_MANIFEST_LIMIT = 1024 * 1024;

async function readView(file, start, end) {
  return new DataView(await file.slice(start, end).arrayBuffer());
}

async function readZipDirectory(file) {
  const tailStart = Math.max(0, file.size - ZIP_TAIL_LIMIT);
  const tail = await readView(file, tailStart, file.size);

  for (let pos = tail.byteLength - ZIP_END_SIZE; pos >= 0; pos -= 1) {
    if (tail.getUint32(pos, true) !== ZIP_EOCD_SIG ||
        pos + ZIP_END_SIZE + tail.getUint16(pos + 20, true) !== tail.byteLength) {
      continue;
    }
    const entries = tail.getUint16(pos + 10, true);
    const length = tail.getUint32(pos + 12, true);
    const offset = tail.getUint32(pos + 16, true);
    if (tail.getUint32(pos + 4, true) !== 0 ||
        tail.getUint16(pos + 8, true) !== entries ||
        length > ZIP_DIRECTORY_LIMIT || offset + length > tailStart + pos) {
      break;
    }
    return { view: await readView(file, offset, offset + length), entries, offset };
  }
  throw new Error("The ZIP archive directory could not be read.");
}

function findZipEntry(directory, entryName) {
  const { view, entries } = directory;
  const decoder = new TextDecoder("utf-8");
  const candidates = [];
  let cursor = 0;
  for (let index = 0; index < entries; index += 1) {
    if (cursor + 46 > view.byteLength || view.getUint32(cursor, true) !== ZIP_CEN_SIG) {
      throw new Error("Truncated ZIP directory.");
    }
    const nameLen = view.getUint16(cursor + 28, true);
    const end = cursor + 46 + nameLen + view.getUint16(cursor + 30, true) + view.getUint16(cursor + 32, true);
    if (end > view.byteLength) {
      throw new Error("Truncated ZIP directory entry.");
    }
    const name = decoder.decode(new Uint8Array(view.buffer, cursor + 46, nameLen));
    if (entryName ? name === entryName : /\.(gba|agb|bin)$/i.test(name)) {
      candidates.push({
        flags: view.getUint16(cursor + 8, true),
        method: view.getUint16(cursor + 10, true),
        compSize: view.getUint32(cursor + 20, true),
        uncompSize: view.getUint32(cursor + 24, true),
        localOff: view.getUint32(cursor + 42, true)
      });
    }
    cursor = end;
  }
  return candidates;
}

async function inflateRaw(compressed, size) {
  if (typeof DecompressionStream === "undefined") {
    throw new Error("DecompressionStream unavailable in this browser.");
  }
  const output = new Uint8Array(size);
  const reader = compressed.stream().pipeThrough(new DecompressionStream("deflate-raw")).getReader();
  let written = 0;
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      if (value.byteLength > output.byteLength - written) {
        await reader.cancel();
        throw new Error("The ZIP entry exceeds its declared size.");
      }
      output.set(value, written);
      written += value.byteLength;
    }
  } finally {
    reader.releaseLock();
  }
  if (written !== output.byteLength) {
    throw new Error("The ZIP entry does not match its declared size.");
  }
  return output;
}

async function extractSingleEntry(file, entryName = null) {
  const directory = await readZipDirectory(file);
  const candidates = findZipEntry(directory, entryName);
  if (candidates.length !== 1) {
    return {
      ok: false,
      code: "rom_zip_contents",
      message: "The ZIP file must contain exactly one .gba file.",
      hint: "Found " + candidates.length + " ROM candidate(s) inside the archive."
    };
  }
  const { flags, method, compSize, uncompSize, localOff } = candidates[0];
  const sizeLimit = entryName ? PAYLOAD_MANIFEST_LIMIT : ROM_SIZE;
  if (uncompSize > sizeLimit) {
    return {
      ok: false,
      code: "rom_too_large",
      message: "The ZIP entry exceeds the permitted size.",
      hint: "Select a clean Pokémon Emerald .gba dump."
    };
  }
  if (flags & 1) throw new Error("The ZIP entry is encrypted.");
  if (method !== 0 && method !== 8) throw new Error("Unsupported ZIP compression method.");
  if (method === 0 && compSize !== uncompSize) throw new Error("Invalid stored ZIP entry size.");
  if (compSize > sizeLimit + ZIP_DEFLATE_OVERHEAD_LIMIT || localOff + 30 > directory.offset) {
    throw new Error("Invalid ZIP entry extent.");
  }

  const local = await readView(file, localOff, localOff + 30);
  if (local.getUint32(0, true) !== ZIP_LOC_SIG ||
      (local.getUint16(6, true) & 1) !== 0 || local.getUint16(8, true) !== method) {
    throw new Error("Corrupted local header in ZIP archive.");
  }
  const dataStart = localOff + 30 + local.getUint16(26, true) + local.getUint16(28, true);
  if (dataStart + compSize > directory.offset) throw new Error("Truncated ZIP entry.");

  const compressed = file.slice(dataStart, dataStart + compSize);
  const bytes = method === 0
    ? new Uint8Array(await compressed.arrayBuffer())
    : await inflateRaw(compressed, uncompSize);
  return { ok: true, bytes };
}


export async function readPayloadManifest(buffer) {
  const bytes = ArrayBuffer.isView(buffer)
    ? new Uint8Array(buffer.buffer, buffer.byteOffset, buffer.byteLength)
    : new Uint8Array(buffer);
  const source = {
    size: bytes.byteLength,
    slice: (start, end) => new Blob([bytes.subarray(start, end)])
  };
  const entry = await extractSingleEntry(source, "web-manifest.json");
  if (!entry.ok) throw new Error("Missing or unreadable web-manifest.json");
  const manifest = JSON.parse(new TextDecoder().decode(entry.bytes));
  if (manifest.kind !== "emeraldvita-web-payload") throw new Error("Invalid web payload");
  return manifest;
}

export async function inspectRomFile(file, allowedSha1s = null) {
  const isZip = file.name.toLowerCase().endsWith(".zip");
  if (!isZip && file.size > ROM_SIZE) {
    return {
      ok: false,
      code: "rom_too_large",
      message: "This file is larger than a 16 MB GBA cartridge.",
      hint: "Only unmodified Pokémon Emerald (BPEE / BPES / BPEF / BPEI) dumps are supported."
    };
  }

  let romBytes;
  try {
    if (isZip) {
      const entry = await extractSingleEntry(file);
      if (!entry.ok) return entry;
      romBytes = entry.bytes;
    } else {
      romBytes = new Uint8Array(await file.arrayBuffer());
    }
  } catch (error) {
    return { ok: false, code: "rom_unreadable", message: error.message, hint: "" };
  }

  let normalized = romBytes;
  if (romBytes.byteLength < ROM_SIZE) {
    normalized = new Uint8Array(ROM_SIZE);
    normalized.set(romBytes, 0);
    normalized.fill(0xff, romBytes.byteLength);
  }

  const title = normalized.byteLength >= 0xc0 ? readAscii(normalized, 0xa0, 0xac) : "";
  const code = normalized.byteLength >= 0xc0 ? readAscii(normalized, 0xac, 0xb0) : "";
  const digest = await crypto.subtle.digest("SHA-1", normalized);
  const sha1 = toHex(digest);

  const allowed = allowedSha1s && allowedSha1s.length > 0 ? allowedSha1s : Object.values(ROM_PROFILES);
  if (!allowed.includes(sha1)) {
    const supportedCodes = Object.entries(ROM_PROFILES)
      .filter(([, h]) => allowed.includes(h))
      .map(([c]) => c);
    const expectedNames = supportedCodes.map((c) => KNOWN_CODES[c] || c).join(" or ");
    const knownName = KNOWN_CODES[code];

    if (knownName && !supportedCodes.includes(code)) {
      return {
        ok: false,
        code: "rom_wrong_game",
        message: `Detected ${knownName} (${code}). Only ${expectedNames} is supported.`,
        hint: `SHA-1: ${sha1}`
      };
    }
    if (supportedCodes.includes(code)) {
      return {
        ok: false,
        code: "rom_modified",
        message: `This is a ${knownName} (${code}) cartridge, but it has been modified or trimmed improperly.`,
        hint: `Expected clean SHA-1 ${ROM_PROFILES[code]} (got ${sha1}). ROM hacks and bad dumps are not supported.`
      };
    }
    return {
      ok: false,
      code: "rom_unsupported",
      message: "This file is not a supported Pokémon Emerald GBA ROM.",
      hint: `Expected ${expectedNames}. Got SHA-1 ${sha1}.`
    };
  }

  const language = ({ E: "en", S: "es", F: "fr", I: "it" })[code[3]] || "en";
  return {
    ok: true,
    code,
    title,
    sha1,
    language,
    name: KNOWN_CODES[code] || title || code,
    normalizedBytes: normalized
  };
}
