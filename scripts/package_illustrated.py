"""Build a reproducible independent skill zip from its declared runtime directories."""
import argparse
import zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "illustrated-writing"
RUNTIME = {
    "agents": {".yaml"},
    "assets": {".css", ".js", ".html"},
    "licenses": {".txt", ".md"},
    "references": {".md"},
    "scripts": {".py"},
    "steps": {".md"},
    "styles": {".md"},
    "workflows": {".md"},
}


def payload():
    yield SKILL / "SKILL.md"
    for folder, extensions in RUNTIME.items():
        directory = SKILL / folder
        if directory.is_symlink():
            raise ValueError(f"refusing linked directory {folder}")
        for path in sorted(directory.iterdir()):
            if not path.name.startswith(".") and path.suffix in extensions:
                yield path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="new .zip path outside the skill")
    args = parser.parse_args()
    if args.out.suffix != ".zip" or SKILL in args.out.resolve().parents:
        parser.error("choose a .zip outside the skill")
    paths = list(payload())
    if any(path.is_symlink() or not path.is_file() for path in paths):
        parser.error("a runtime file is missing or is a symlink")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.out, "x") as archive:
        for path in paths:
            entry = zipfile.ZipInfo(path.relative_to(SKILL.parent).as_posix())
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    print(f"{args.out} ({len(paths)} files)")


if __name__ == "__main__":
    main()
