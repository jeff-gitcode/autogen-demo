"""Evidence manifest builder, validator and ZIP export."""

import hashlib
import json
import zipfile
from pathlib import Path

REQUIRED_FILES = ["run.json", "events.jsonl", "execution-summary.json"]
REQUIRED_DIRS = ["agents", "observability", "tests", "screenshots", "videos", "artifacts"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_manifest(run_dir: Path) -> dict:
    for d in REQUIRED_DIRS:
        (run_dir / d).mkdir(parents=True, exist_ok=True)
    files: dict[str, dict] = {}
    for name in REQUIRED_FILES:
        p = run_dir / name
        if p.exists():
            files[name] = {"sha256": sha256(p), "bytes": p.stat().st_size}
    for d in REQUIRED_DIRS:
        for p in sorted((run_dir / d).rglob("*")):
            if p.is_file():
                rel = p.relative_to(run_dir).as_posix()
                files[rel] = {"sha256": sha256(p), "bytes": p.stat().st_size}
    manifest = {"run_id": run_dir.name, "status": "completed", "files": files, "dirs": REQUIRED_DIRS}
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def validate_manifest(run_dir: Path) -> bool:
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    for name, info in manifest.get("files", {}).items():
        p = run_dir / name
        if not p.exists() or sha256(p) != info.get("sha256"):
            return False
    return all((run_dir / d).exists() for d in manifest.get("dirs", []))


def export_zip(run_dir: Path, dest: Path) -> Path:
    build_manifest(run_dir)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in run_dir.rglob("*"):
            if p.is_file():
                zf.write(p, p.relative_to(run_dir.parent))
    return dest
