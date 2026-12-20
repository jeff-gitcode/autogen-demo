"""Tool allowlist and workspace sandbox."""

from pathlib import Path

ALLOWED_COMMANDS = {"pytest", "python -m pytest", "echo"}
ALLOWED_PATHS = {Path("src"), Path("tests"), Path("evidence"), Path("docs/evidence-poc")}


def command_allowed(command: str) -> bool:
    return command.strip() in ALLOWED_COMMANDS


def path_allowed(path: Path) -> bool:
    resolved = path.resolve()
    return any(resolved.is_relative_to(p.resolve()) for p in ALLOWED_PATHS)
