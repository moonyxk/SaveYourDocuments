"""Datenordner und lokale Programmkonfiguration (ohne Geheimnisse)."""

from __future__ import annotations

import json
import os
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

APP_DIR_NAME = "SaveYourDocuments"
VAULT_NAME = "archiv.syd"


def resolve_safe_dir(raw: str | os.PathLike[str]) -> Path:
    candidate = Path(raw)
    if ".." in candidate.parts:
        raise ValueError("Relative Pfadsprünge ('..') sind nicht erlaubt.")
    resolved = candidate.resolve()
    anchor = Path(resolved.anchor) if resolved.anchor else Path("/")
    if not resolved.is_relative_to(anchor):
        raise ValueError("Ungültiger Pfad.")
    return resolved


def resolve_ui_dir(raw: str | os.PathLike[str]) -> Path:
    """Resolve the explicitly selected UI path; parent-relative paths are valid here."""
    return Path(raw).resolve()


def data_dir() -> Path:
    env = os.environ.get("SYD_DATA_DIR")
    if env:
        p = resolve_safe_dir(env)
    elif sys.platform == "win32":
        p = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / APP_DIR_NAME
    else:
        p = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / APP_DIR_NAME
    p.mkdir(parents=True, exist_ok=True)
    return p


@dataclass
class AppConfig:
    mode: str | None = None  # "key" | "password"
    setup_done: bool = False
    vault_path: str | None = None
    backup_dir: str | None = None
    backup_keep: int = 7
    last_backup: str | None = None
    last_integrity_check: str | None = None
    firewall_prompted: bool = False
    telemetry_enabled: bool = True
    autostart_enabled: bool | None = None

    @classmethod
    def load(cls, root: Path) -> AppConfig:
        f = root / "config.json"
        if not f.exists():
            return cls()
        try:
            raw = json.loads(f.read_text("utf-8"))
        except (OSError, json.JSONDecodeError):
            return cls()
        known = {k: v for k, v in raw.items() if k in cls.__dataclass_fields__}
        return cls(**known)

    def save(self, root: Path) -> None:
        root.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=root, prefix=".config-", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(asdict(self), fh, indent=2)
        os.replace(tmp, root / "config.json")


class Paths:
    def __init__(self, root: Path | None = None):
        self.root = resolve_safe_dir(root) if root is not None else data_dir()
        self.root.mkdir(parents=True, exist_ok=True)  # NOSONAR
        self.logs = self.root / "logs"
        self.staging = self.root / "eingang"
        self.certs = self.root / "zertifikate"
        self.key_file = self.root / "schluessel.json"
        for d in (self.logs, self.staging, self.certs):
            d.mkdir(parents=True, exist_ok=True)

    def vault(self, cfg: AppConfig) -> Path:
        return resolve_safe_dir(cfg.vault_path) if cfg.vault_path else self.root / VAULT_NAME

    def backups(self, cfg: AppConfig) -> Path:
        d = resolve_safe_dir(cfg.backup_dir) if cfg.backup_dir else self.root / "sicherungen"
        d.mkdir(parents=True, exist_ok=True)
        return d
