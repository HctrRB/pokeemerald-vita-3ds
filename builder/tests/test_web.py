"""End-to-end and unit test suite for pokeemerald_vita_builder."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest import mock
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "builder"))
sys.path.insert(0, str(ROOT / "tools" / "vita_pak"))

from pokeemerald_vita_builder import build as vb  # noqa: E402
from pokeemerald_vita_builder import followers as fl  # noqa: E402
from pokeemerald_vita_builder import followers_sources as fls  # noqa: E402
from pokeemerald_vita_builder import pak as vpak  # noqa: E402
from pokeemerald_vita_builder import precompiled as pc  # noqa: E402
from pokeemerald_vita_builder import recipe as rcp  # noqa: E402
from pokeemerald_vita_builder import ui_atlas  # noqa: E402
from pokeemerald_vita_builder import vtree  # noqa: E402
from pokeemerald_vita_builder import web  # noqa: E402
from pokeemerald_vita_builder import webmanifest as wm  # noqa: E402
import release_audit as ra  # noqa: E402
from translation_literals import translation_mask  # noqa: E402


ROM_US = ROOT / "rom us" / "Pokemon - Emerald Version (USA, Europe).gba"
ROM_ES = ROOT / "rom esp" / "Pokemon - Edicion Esmeralda (Spain).gba"
DIST_ZIP = ROOT / "dist" / "EmeraldVita-WebPayload.zip"
BUILD_EN = ROOT / "build-vita"
BUILD_ES = ROOT / "build-vita-es"


def _minimal_gba_rom(code: bytes = b"BPEE", size: int = 0x4000) -> bytes:
    buf = bytearray(size)
    buf[0xA0:0xAC] = b"POKEMON EMER"
    buf[0xAC:0xB0] = code
    return bytes(buf)


def _minimal_ui_atlas(with_gba_sprite: bool = False) -> bytes:
    font_count = 0
    glyph_count = 0
    sprite_count = 1
    tex_w, tex_h = 8, 8
    header = struct.pack(
        ui_atlas.HEADER_FMT,
        ui_atlas.UI2A_MAGIC,
        ui_atlas.UI2A_VERSION,
        tex_w,
        tex_h,
        0,
        0,
        0,
        0,
        font_count,
        glyph_count,
        sprite_count,
    )
    sw, sh = (2, 2) if with_gba_sprite else (0, 0)
    sprite = struct.pack(ui_atlas.SPRITE_FMT, 0, 0, 0, sw, sh)
    pixels = bytearray(tex_w * tex_h * 2)
    if with_gba_sprite:
        pixels[0:4] = b"\xff\x7f\xff\x7f"
        pixels[16:20] = b"\xff\x7f\xff\x7f"
    return header + sprite + bytes(pixels)


def _minimal_precompiled_program() -> bytes:
    payload = b"TEST_GEN_DATA"
    return bytes([pc.LIT, len(payload)]) + payload


def _build_synthetic_payload(tmp: Path, rom: bytes) -> Path:
    """Create a minimal valid EmeraldVita-WebPayload.zip matching `rom`."""
    rom_sha1 = hashlib.sha1(rom).hexdigest()
    gen_data = b"GEN_OUT"
    prog = bytes([pc.LIT, len(gen_data)]) + gen_data
    test_crc = zlib.crc32(rom[0x100:0x110])
    abi = vpak.engine_abi([("data/test.bin", 16, test_crc)])

    orig_atlas = _minimal_ui_atlas(with_gba_sprite=True)
    clean_atlas = ui_atlas.strip_ui_atlas(orig_atlas)

    rcp_obj = rcp.Recipe(
        engine_abi=abi,
        rom_sha1=rom_sha1,
        release="0.0.1-test",
        entries=[
            {"path": "data/test.bin", "size": 16, "crc": test_crc, "ops": [["C", 0x100, 16]]},
        ],
        bitmaps=[],
        literals=prog,
        generated=[
            {"path": "voxel/regions.bin", "size": len(gen_data), "crc": zlib.crc32(gen_data), "ops": [["V", 0, len(prog)]]},
        ],
        inputs=[],
        vtree={},
        ui_atlas_crc=zlib.crc32(orig_atlas),
    )
    blobs = {
        "licenses/LICENSE": b"MIT Test License\n",
        "licenses/NOTICE.md": b"Notice Test\n",
        "payload/eboot.bin": b"ELF_TEST_EBOOT",
        "payload/sce_sys/param.sfo": b"SFO0",
        "payload/sce_sys/icon0.png": b"PNG_ICON",
        "payload/sce_sys/pic0.png": b"PNG_PIC",
        "payload/sce_sys/livearea/contents/bg.png": b"PNG_BG",
        "payload/sce_sys/livearea/contents/startup.png": b"PNG_START",
        "payload/sce_sys/livearea/contents/template.xml": b"<livearea/>",
        "payload/voxel/trees.rgba5551": b"TREE",
        "payload/emeraldvita.recipe": rcp_obj.to_bytes(),
        "payload/ui2/ui_atlas_clean.bin": clean_atlas,
        "payload/assets/asset_index.bin": b"AIDX",
        "payload/gamedata/gamedata.rel": b"GDRE",
        "payload/scripts/scripts.rel": b"SCRE",
        "payload/sound/songs.rel": b"SORE",
        "payload/engine/abi.bin": struct.pack("<I", abi),
        "python/pokeemerald_vita_builder/__init__.py": b'__version__ = "0.1.0"\n',
    }
    ref = lambda p: {"path": p, "sha256": hashlib.sha256(blobs[p]).hexdigest(), "size": len(blobs[p])}
    manifest = {
        "schemaVersion": wm.SCHEMA_VERSION,
        "kind": wm.KIND,
        "version": "0.0.1-test",
        "builderVersion": "0.1.0",
        "dataAbi": f"{abi:08x}",
        "supportedRoms": [{"name": "Test Emerald", "code": "BPEE", "sha1": rom_sha1, "language": "en"}],
        "entrypoint": dict(wm.ENTRYPOINT),
        "assets": {
            "eboot": ref("payload/eboot.bin"),
            "paramSfo": ref("payload/sce_sys/param.sfo"),
            "recipe": ref("payload/emeraldvita.recipe"),
            "uiAtlasClean": ref("payload/ui2/ui_atlas_clean.bin"),
            "assetIndex": ref("payload/assets/asset_index.bin"),
            "gamedataRel": ref("payload/gamedata/gamedata.rel"),
            "scriptsRel": ref("payload/scripts/scripts.rel"),
            "songsRel": ref("payload/sound/songs.rel"),
            "abi": ref("payload/engine/abi.bin"),
        },
        "files": [ref(p) for p in sorted(blobs)],
    }
    wm.validate(manifest)
    blobs[wm.MANIFEST_NAME] = json.dumps(manifest).encode("utf-8")

    zpath = tmp / wm.PAYLOAD_NAME
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for k, v in sorted(blobs.items()):
            zf.writestr(k, v)
    return zpath


class BuilderUnitTests(unittest.TestCase):
    def test_pak_roundtrip(self) -> None:
        items = {"alpha/one.bin": b"hello world", "beta/two.bin": bytes(range(64))}
        rom_sha1 = b"\xab" * 20
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "test.pak"
            vpak.write_pak(p, items.items(), abi=0xDEADBEEF, rom_sha1=rom_sha1)
            with vpak.PakReader(p) as rd:
                self.assertEqual(rd.engine_abi, 0xDEADBEEF)
                self.assertEqual(rd.rom_sha1, rom_sha1)
                rd.verify()
                for k, v in items.items():
                    row = rd.find(k)
                    self.assertIsNotNone(row)
                    self.assertEqual(rd.read_entry(row), v)

    def test_precompiled_tile_run_left_and_pica(self) -> None:
        # Build one 4bpp tile: pixels in row 0 are [0,1,2,3,4,5,6,7]
        tile_row0 = bytes([0x10, 0x32, 0x54, 0x76])
        tile_bytes = tile_row0 + bytes(28)
        pal_bytes = struct.pack("<16H", *[0x0421 * i for i in range(16)])

        class FakeSources:
            def __init__(self) -> None:
                self.paths = {"t": tile_bytes, "p": pal_bytes}
                self._cache: dict = {}

            def palette(self, path: str) -> list[int]:
                pal = struct.unpack("<16H", self.paths[path])
                return [pc.texel(c) for c in pal]

            def tile(self, t_path: str, tile_id: int, p_path: str) -> list[int]:
                pal = self.palette(p_path)
                px: list[int] = []
                for b in self.paths[t_path][tile_id * 32 : tile_id * 32 + 32]:
                    px.extend((pal[b & 15], pal[b >> 4]))
                return px

        src = FakeSources()
        expected_pal = src.palette("p")
        # Request 4 pixels horizontally flipped starting at index 5 down to 2 (col=5, left=1, alpha=1)
        prog = bytearray()
        prog += bytes([pc.PATHS, 2, 1]) + b"t" + bytes([1]) + b"p"
        prog += bytes([pc.SRCS, 1, 0, 0, 1])
        prog += bytes([pc.TEX, 8, 8, pc.RASTER])
        prog += bytes([pc.TILE_RUN | ((4 - 1) << 2), 0, 0 | (5 << 3) | (1 << 6)])
        prog += bytes([pc.SKIP_RUN, 60])
        out = pc.run(bytes(prog), src)
        got_first4 = struct.unpack_from("<4H", out, 0)
        self.assertEqual(got_first4, tuple(expected_pal[i] for i in (5, 4, 3, 2)))

    def test_vtree_and_followers_unit(self) -> None:
        rom = _minimal_gba_rom()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            spec = {
                "layouts_table_label": "gMapLayouts",
                "tilesets": {},
                "layouts": [{"id": "LAYOUT_TEST", "rom": None}],
                "map_types": {},
                "maps": [],
                "connection_directions": {},
                "metatiles_h": [],
                "headers_h": [],
                "behaviors": {"MB_NORMAL": 0},
            }
            fake_rcp = rcp.Recipe(
                engine_abi=1,
                rom_sha1=hashlib.sha1(rom).hexdigest(),
                release="0.0.1",
                entries=[],
                bitmaps=[],
                literals=b"DATA",
                generated=[],
                inputs=[{"path": "data/dummy.bin", "size": 4, "crc": zlib.crc32(b"DATA"), "ops": [["L", 0, 4]]}],
                vtree=spec,
                ui_atlas_crc=0,
            )
            vtree.build_tree(rom, fake_rcp, root)
            self.assertTrue((root / "data/layouts/layouts.json").is_file())
            self.assertIn("enum {", (root / "include/constants/metatile_behaviors.h").read_text())

            corpus = "\n".join(["Text File : 265", "---"] + ["Hello!", "{PLAYER} smiled."] * (fl.TEXT_COUNT // 2) + ["Bye!"] + ["~~~"])
            text_bin = fl.convert_texts(corpus)
            self.assertTrue(len(text_bin) > 0)
            blob = fl.pack_followers_pak({"text/en.bin": text_bin, "mon/0001.bin": bytes(64)})
            self.assertEqual(blob[:4], b"PKF1")

    def test_shared_english_and_portuguese_cartridge(self) -> None:
        sha1 = "a" * 40
        rom = {"name": "English Emerald", "code": "BPEE", "sha1": sha1, "language": "en"}
        manifest = {
            "supportedRoms": [rom],
            "dataAbi": "12345678",
            "assets": {},
            "variants": [{"language": "pt_br", "rom": rom, "dataAbi": "abcdef01", "assets": {}}],
        }
        self.assertEqual(wm.variant_for(manifest, sha1)["language"], "en")
        self.assertEqual(wm.variant_for(manifest, sha1, "pt_br")["dataAbi"], "abcdef01")
        self.assertIsNone(wm.variant_for(manifest, "b" * 40, "pt_br"))

    def test_catalog_mask_requires_short_text_boundary(self) -> None:
        short_text = b"abc\xff"
        long_text = b"longer"
        data = b"xabc\xff\x00abc\xfflonger"
        self.assertEqual(translation_mask(data, {long_text}, {short_text}),
                         bytearray(6) + bytearray([1] * 10))

    def test_synthetic_web_build_and_audit(self) -> None:
        rom = _minimal_gba_rom(size=16 * 1024 * 1024)
        with tempfile.TemporaryDirectory() as td:
            t = Path(td)
            rom_path = t / "test.gba"
            rom_path.write_bytes(rom)
            zpath = _build_synthetic_payload(t, rom)
            out_vpk = t / "out.vpk"
            fake_decoded = {ui_atlas.SPRITE_NAMES[0]: (2, 2, [0x7FFF, 0x7FFF, 0x7FFF, 0x7FFF])}

            # 1. Clean build reading web-manifest.json directly from the payload ZIP
            with mock.patch.object(ui_atlas, "_decode_gba_sprites", return_value=fake_decoded):
                res = web.run_web_build(rom_path, zpath, out_vpk, fetch_followers=False)
            payload = json.loads(res)
            self.assertTrue(payload["ok"], payload)
            self.assertTrue(out_vpk.is_file())
            with zipfile.ZipFile(out_vpk, "r") as zf:
                names = set(zf.namelist())
                self.assertIn("eboot.bin", names)
                self.assertIn("emeraldvita.pak", names)
                self.assertIn("voxel/regions.bin", names)
                self.assertEqual(zf.read("voxel/regions.bin"), b"GEN_OUT")

            # 2. Modified ROM is rejected cleanly with structured error code
            bad_rom = t / "bad.gba"
            bad_rom.write_bytes(b"\x01" * 16 + rom[16:])
            bad_res = json.loads(web.run_web_build(bad_rom, zpath, out_vpk, fetch_followers=False))
            self.assertFalse(bad_res["ok"])
            self.assertEqual(bad_res["error"]["code"], "rom_modified")

            findings, _ = ra.audit_web_payload(zpath, [ra.RomIndex(rom[: 64 * 1024], "synth")], {}, max_own_texels=0, tolerance=256)
            self.assertEqual(findings, [])


CUSTOMIZABLE_SCE_SYS = {
    "sce_sys/icon0.png",
    "sce_sys/pic0.png",
    "sce_sys/livearea/contents/bg.png",
    "sce_sys/livearea/contents/startup.png",
}


@unittest.skipUnless(DIST_ZIP.is_file() and ROM_US.is_file() and BUILD_EN.is_dir(), "Requires real EN build, ROM, and WebPayload")
class RealBuildParityTests(unittest.TestCase):
    def _assert_vpk_entry(self, got_zf: zipfile.ZipFile, want_zf: zipfile.ZipFile, name: str, custom_override: bytes | None = None) -> None:
        if custom_override is not None:
            self.assertEqual(zlib.crc32(got_zf.read(name)), zlib.crc32(custom_override), f"Mismatch on {name}")
            return
        if name in CUSTOMIZABLE_SCE_SYS:
            disk = (ROOT / "vita" / name).read_bytes()
            self.assertEqual(zlib.crc32(got_zf.read(name)), zlib.crc32(disk), f"Neutral sce_sys mismatch on {name}")
            return
        self.assertEqual(zlib.crc32(got_zf.read(name)), zlib.crc32(want_zf.read(name)), f"VPK entry mismatch on {name}")

    def test_en_web_build_parity_with_native(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_vpk = Path(td) / "en.vpk"
            res = json.loads(web.run_web_build(ROM_US, DIST_ZIP, out_vpk, fetch_followers=False))
            self.assertTrue(res["ok"], res)
            with zipfile.ZipFile(out_vpk, "r") as got_zf, zipfile.ZipFile(BUILD_EN / "pokeemerald.vpk", "r") as want_zf:
                got_names = set(got_zf.namelist())
                want_names = set(want_zf.namelist())
                # Web build with fetch_followers=False omits followers/followers.pak
                self.assertEqual(got_names, want_names - {"followers/followers.pak"})
                for name in sorted(got_names):
                    self._assert_vpk_entry(got_zf, want_zf, name)
                self.assertEqual(got_zf.read("emeraldvita.pak"), (BUILD_EN / "emeraldvita.pak").read_bytes())

    @unittest.skipUnless(ROM_ES.is_file() and BUILD_ES.is_dir(), "Requires ES build and ES ROM")
    def test_es_web_build_parity_with_native(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_vpk = Path(td) / "es.vpk"
            res = json.loads(web.run_web_build(ROM_ES, DIST_ZIP, out_vpk, fetch_followers=False))
            self.assertTrue(res["ok"], res)
            rd_es = vpak.PakReader(BUILD_ES / "emeraldvita.pak")
            try:
                es_clean = ui_atlas.strip_ui_atlas((BUILD_ES / "ui2" / "ui_atlas.bin").read_bytes())
                expected_es_atlas = ui_atlas.rebuild_ui_atlas(es_clean, lambda rel: rd_es.read_entry(rd_es.find(rel)))
            finally:
                rd_es.close()
            with zipfile.ZipFile(out_vpk, "r") as got_zf, zipfile.ZipFile(BUILD_ES / "pokeemerald.vpk", "r") as want_zf:
                got_names = set(got_zf.namelist())
                want_names = set(want_zf.namelist())
                self.assertEqual(got_names, want_names - {"followers/followers.pak"})
                self.assertIn("ui2/locale.bin", got_names)
                self.assertEqual(got_zf.read("emeraldvita.pak"), (BUILD_ES / "emeraldvita.pak").read_bytes())
                self.assertEqual(got_zf.read("voxel/buildings.bin"), (BUILD_ES / "voxel" / "buildings.bin").read_bytes())
                self.assertEqual(got_zf.read("ui2/ui_atlas.bin"), expected_es_atlas)
                for name in sorted(got_names - {"voxel/buildings.bin", "ui2/ui_atlas.bin"}):
                    self._assert_vpk_entry(got_zf, want_zf, name)

    @unittest.skipUnless((ROOT / "assets" / "followers" / "text" / "en.bin").is_file() and (BUILD_EN / "followers.pak").is_file(), "Requires local followers assets")
    def test_followers_pak_parity(self) -> None:
        fdir = ROOT / "assets" / "followers"
        files = {
            p.relative_to(fdir).as_posix(): p.read_bytes()
            for p in sorted(fdir.rglob("*.bin"))
            if p.is_file()
        }
        packed = fl.pack_followers_pak(files)
        self.assertEqual(packed, (BUILD_EN / "followers.pak").read_bytes())


class WebFrontendTests(unittest.TestCase):
    def test_web_manifest_and_assets_integrity(self) -> None:
        web_root = ROOT / "web"
        manifest = json.loads((web_root / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["i18n"]["storageKey"], "emerald_vita_lang")
        self.assertEqual(manifest["i18n"]["supportedLanguages"], ["en", "es"])

        design_css = (web_root / "css" / "design-system.css").read_text(encoding="utf-8")
        for token_name, token_val in manifest["tokens"].items():
            self.assertIn(f"{token_name}: {token_val};", design_css)

        logos = manifest["assets"]["web"]["logos"]
        self.assertEqual(logos["compact"]["en"]["height"], logos["compact"]["es"]["height"])
        self.assertEqual(logos["full"]["en"]["height"], logos["full"]["es"]["height"])

        for group in ("compact", "full"):
            for lang in ("en", "es"):
                spec = logos[group][lang]
                png_bytes = (web_root / spec["png"]).read_bytes()
                self.assertEqual(png_bytes[:8], b"\x89PNG\r\n\x1a\n")
                w, h = struct.unpack(">II", png_bytes[16:24])
                self.assertEqual((w, h), (spec["width"], spec["height"]))
                webp_bytes = (web_root / spec["webp"]).read_bytes()
                self.assertEqual(webp_bytes[:4], b"RIFF")
                self.assertEqual(webp_bytes[8:12], b"WEBP")

        for key in ("heroHeader21x9", "favicon512", "favicon32"):
            spec = manifest["assets"]["web"]["media"][key]
            png_bytes = (web_root / spec["png"]).read_bytes()
            w, h = struct.unpack(">II", png_bytes[16:24])
            self.assertEqual((w, h), (spec["width"], spec["height"]))

        captures = manifest["gallery"]["captures"]
        self.assertEqual(len(captures), 11)
        for cap in captures:
            jpg_p = web_root / cap["jpg"]
            webp_p = web_root / cap["webp"]
            self.assertTrue(jpg_p.is_file(), cap["jpg"])
            self.assertTrue(webp_p.is_file(), cap["webp"])
            webp_raw = webp_p.read_bytes()
            self.assertEqual(webp_raw[:4], b"RIFF")
            self.assertEqual(webp_raw[8:12], b"WEBP")

        for rel, want_wh in (
            ("vita/sce_sys/icon0.png", (128, 128)),
            ("vita/sce_sys/pic0.png", (960, 544)),
            ("vita/sce_sys/livearea/contents/bg.png", (840, 500)),
            ("vita/sce_sys/livearea/contents/startup.png", (280, 158)),
        ):
            raw = (ROOT / rel).read_bytes()
            w, h, bd, ct = struct.unpack(">IIBB", raw[16:26])
            self.assertEqual((w, h), want_wh, rel)
            self.assertEqual((bd, ct), (8, 3), f"{rel} must be 8-bit indexed PNG")
            self.assertNotIn(b"tRNS", raw, f"{rel} must not carry transparency chunk")

    def test_html_design_rules_and_i18n_parity(self) -> None:
        from html.parser import HTMLParser
        import re

        web_root = ROOT / "web"
        html_text = (web_root / "index.html").read_text(encoding="utf-8")
        i18n_js = (web_root / "js" / "i18n.js").read_text(encoding="utf-8")
        app_css = (web_root / "css" / "app.css").read_text(encoding="utf-8")

        self.assertIn('STORAGE_KEY = "emerald_vita_lang"', i18n_js)

        en_body = i18n_js.split("  en: {", 1)[1].split("  es: {", 1)[0]
        es_body = i18n_js.split("  es: {", 1)[1].split("});", 1)[0]
        en_keys = set(re.findall(r"^\s{4}([a-z0-9_]+):", en_body, flags=re.M))
        es_keys = set(re.findall(r"^\s{4}([a-z0-9_]+):", es_body, flags=re.M))
        self.assertEqual(en_keys, es_keys, f"EN/ES key mismatch: {en_keys ^ es_keys}")

        class Inspector(HTMLParser):
            def __init__(self) -> None:
                super().__init__()
                self.i18n_keys: list[str] = []
                self.in_capture_slot = 0
                self.capture_slot_count = 0
                self.capture_slot_imgs = 0

            def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
                ad = dict(attrs)
                if ad.get("data-i18n"):
                    self.i18n_keys.append(ad["data-i18n"] or "")
                cls = (ad.get("class") or "").split()
                if "vita-capture-slot" in cls:
                    self.capture_slot_count += 1
                    self.in_capture_slot += 1
                elif self.in_capture_slot > 0 and tag == "img":
                    self.capture_slot_imgs += 1

            def handle_endtag(self, tag: str) -> None:
                if self.in_capture_slot > 0 and tag == "div":
                    self.in_capture_slot -= 1

        ins = Inspector()
        ins.feed(html_text)
        self.assertEqual(ins.capture_slot_count, 11)
        self.assertEqual(ins.capture_slot_imgs, 11, "All 11 .vita-capture-slot elements must display console captures")
        for key in ins.i18n_keys:
            self.assertIn(key, en_keys, f"HTML data-i18n={key!r} missing from i18n.js")

        # Verify --accent-pokeball is strictly isolated to invalid/error states
        for block in app_css.split("}"):
            if "--accent-pokeball" in block or "225, 29, 72" in block:
                selector = block.split("{", 1)[0].strip()
                self.assertTrue(
                    "invalid" in selector or "alert-error" in selector,
                    f"--accent-pokeball leaked outside error state: {selector!r}",
                )

    def test_worker_and_serve_web_contract(self) -> None:
        import serve_web as sw

        worker_js = (ROOT / "web" / "js" / "builder-worker.js").read_text(encoding="utf-8")
        self.assertIn('loadPackage("lzma")', worker_js)
        self.assertIn("EmeraldVita-WebPayload.zip", worker_js)
        self.assertIn("web-manifest.json", worker_js)
        self.assertIn("pokeemerald.vpk", worker_js)
        self.assertIn("prep.entrypoint.module", worker_js)
        self.assertIn("prep.entrypoint.function", worker_js)

        dummy = sw.WebBuilderRequestHandler.__new__(sw.WebBuilderRequestHandler)
        dummy.directory = str((ROOT / "web").resolve())
        dummy._dist_dir = (ROOT / "dist").resolve()

        self.assertEqual(Path(dummy.translate_path("/index.html")).resolve(), (ROOT / "web" / "index.html").resolve())
        self.assertEqual(Path(dummy.translate_path("/manifest.json")).resolve(), (ROOT / "web" / "manifest.json").resolve())
        if (ROOT / "dist" / "web-manifest.json").is_file():
            self.assertEqual(
                Path(dummy.translate_path("/web-manifest.json?v=1")).resolve(),
                (ROOT / "dist" / "web-manifest.json").resolve(),
            )
            wm.validate(json.loads((ROOT / "dist" / "web-manifest.json").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
