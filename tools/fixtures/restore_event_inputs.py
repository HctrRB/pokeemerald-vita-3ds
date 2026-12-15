"""Restore ignored F6 event inputs from an existing Emerald 3DS v0.6.0 checkout."""
import argparse
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "95b49135dfba3e3a14247766310ec08612a31bdf"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    args = parser.parse_args()
    base = ["git", "-C", str(args.upstream)]
    prefix = SOURCE + ":patches/pokeemerald"
    entries = subprocess.check_output(base + ["ls-tree", "--name-only", prefix], text=True)
    pending = []
    for number in ("0097", "0098", "0099"):
        name, = [line for line in entries.splitlines() if line.startswith(number + "-")]
        patch = subprocess.check_output(base + ["show", prefix + "/" + name])
        for chunk in re.split(rb"(?m)(?=^diff --git a/)", patch)[1:]:
            path = chunk.splitlines()[0].split(b" b/")[1].decode()
            if not re.fullmatch(r"data/(?:layouts|tilesets)/[\w/]+\.(?:png|bin|pal)", path):
                continue
            subprocess.run(["git", "check-ignore", "-q", "--", path], cwd=ROOT, check=True)
            cmd = ["git", "apply", "--check"]
            if subprocess.run(cmd + ["--reverse"], cwd=ROOT, input=chunk,
                              stderr=subprocess.DEVNULL).returncode == 0:
                continue
            subprocess.run(cmd, cwd=ROOT, input=chunk, check=True)
            pending.append(chunk)
    if pending:
        subprocess.run(["git", "apply", "-"], cwd=ROOT, input=b"".join(pending), check=True)
    print(f"Restored {len(pending)} private event inputs. Run make -f vita/assets.mk before building.")


if __name__ == "__main__":
    main()
