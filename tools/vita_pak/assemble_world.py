"""Assemble the Spanish Mundo candidate from verified local v0.6.0 data."""
import argparse
import copy
import hashlib
from pathlib import Path
import tempfile
import zipfile


EXPECTED = {
    "buildings": "d9733b0a7a78b4a9dc5593c39db907de9e36673bd62dbda8227c87cfe1f9eb21",
    "regions": "a815c8053556eef514c958926384ca0dadcbe7994d5137f32fd2eb21a98fb008",
    "relief": "8042d857ed000cbc3473669a6ced1d862af3bb36e46f7f9493d50bbbedab02f0",
    "signposts": "3ce1ff16da69a7e4d8072bd7763124265e6a9feb6e2b5be124ab15385ddacef2",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", required=True, type=Path)
    parser.add_argument("--world-dir", required=True, type=Path)
    args = parser.parse_args()
    base = args.build_dir / "pokeemerald.vpk"
    target = args.build_dir / "Emerald-Vita-ES-Mundo.vpk"
    changes = {}
    for name, digest in EXPECTED.items():
        path = args.world_dir / f"official-{name}.bin"
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"Unexpected Spanish world digest for {name}")
        changes[f"voxel/{name}.bin"] = data

    with tempfile.TemporaryDirectory(dir=args.build_dir) as folder:
        staged = Path(folder) / target.name
        with zipfile.ZipFile(base) as src:
            names = src.namelist()
            if len(names) != len(set(names)) or not changes.keys() <= set(names):
                raise SystemExit("Missing or duplicate world entries")
            if b"PKEM00001" not in src.read("sce_sys/param.sfo"):
                raise SystemExit("Unexpected title ID")
            with zipfile.ZipFile(staged, "w", allowZip64=False) as dst:
                for info in src.infolist():
                    dst.writestr(copy.copy(info), changes.get(info.filename, src.read(info)))
            with zipfile.ZipFile(staged) as check:
                if names != check.namelist() or check.testzip() is not None:
                    raise SystemExit("World archive integrity failure")
                for name in names:
                    if check.read(name) != changes.get(name, src.read(name)):
                        raise SystemExit(f"Content mismatch for {name}")
        staged.replace(target)
    print(target, hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
