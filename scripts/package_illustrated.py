"""Build a reproducible unified press skill zip (with embedded Sepia multi-pass engine) from declared runtime directories."""
import argparse
import os
import zipfile
from pathlib import Path

SKILLS_ROOT = Path(__file__).resolve().parents[1] / "skills"
SKILL = SKILLS_ROOT / "press"

PRESS_RUNTIME = {
    "agents": {".yaml"},
    "assets": {".css", ".js", ".html"},
    "licenses": {".txt", ".md"},
    "references": {".md"},
    "scripts": {".py"},
}


def walk_runtime(skill_dir: Path, runtime: dict[str, set[str]]):
    yield skill_dir / "SKILL.md"
    for folder, extensions in runtime.items():
        directory = skill_dir / folder
        if directory.is_symlink():
            raise ValueError(f"refusing linked directory {directory.relative_to(SKILLS_ROOT)}")
        for dirpath, dirnames, filenames in os.walk(directory, followlinks=False):
            current = Path(dirpath)
            for d in list(dirnames):
                sub = current / d
                if d.startswith("."):
                    dirnames.remove(d)
                elif sub.is_symlink():
                    raise ValueError(f"refusing linked directory {sub.relative_to(SKILLS_ROOT)}")
            dirnames.sort()
            for name in sorted(filenames):
                path = current / name
                if not name.startswith(".") and path.suffix in extensions:
                    yield path


def payload():
    yield from walk_runtime(SKILL, PRESS_RUNTIME)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="new .zip path outside skills/")
    args = parser.parse_args()
    resolved_out = args.out.resolve()
    if args.out.suffix != ".zip" or SKILLS_ROOT in resolved_out.parents or resolved_out == SKILLS_ROOT:
        parser.error("choose a .zip outside skills/")
    paths = list(payload())
    if any(path.is_symlink() or not path.is_file() for path in paths):
        parser.error("a runtime file is missing or is a symlink")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.out, "x") as archive:
        for path in paths:
            entry = zipfile.ZipInfo(path.relative_to(SKILLS_ROOT).as_posix())
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    print(f"{args.out} ({len(paths)} files)")


if __name__ == "__main__":
    main()
