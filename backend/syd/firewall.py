"""Windows-Firewall-Regeln fuer den LocalSend-Empfang (nur im lokalen Netz)."""

from __future__ import annotations

import base64
import subprocess
import sys

RULE_NAME = "Save Your Documents (LocalSend TCP)"
DISCOVERY_RULE_NAME = "Save Your Documents (LocalSend UDP)"
LEGACY_RULE_NAME = "Save Your Documents (LocalSend)"
BACKEND_EXE = "syd-backend.exe"
_FIREWALL_RULES_KEY = (
    r"SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy\FirewallRules"
)
_NO_WINDOW = 0x08000000


def supported() -> bool:
    return sys.platform == "win32"


def _named_rule_exists(name: str) -> bool | None:
    try:
        out = subprocess.run(
            ["netsh", "advfirewall", "firewall", "show", "rule", f"name={name}"],
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=_NO_WINDOW,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.returncode == 0


def _iter_firewall_rule_strings() -> list[str] | None:
    if not supported():
        return None
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, _FIREWALL_RULES_KEY) as key:
            count = winreg.QueryInfoKey(key)[1]
            values: list[str] = []
            for idx in range(count):
                _name, data, _kind = winreg.EnumValue(key, idx)
                if isinstance(data, str):
                    values.append(data)
            return values
    except OSError:
        return None


def _is_blocking_backend_rule(rule_spec: str) -> bool:
    """Erkennt eingehende Windows-Defender-Blockregeln auf syd-backend.exe im privaten Profil."""
    fields: dict[str, list[str]] = {}
    for token in rule_spec.split("|"):
        if "=" not in token:
            continue
        k, v = token.split("=", 1)
        fields.setdefault(k.strip().lower(), []).append(v.strip())
    actions = {v.lower() for v in fields.get("action", ())}
    active = {v.lower() for v in fields.get("active", ())}
    dirs = {v.lower() for v in fields.get("dir", ())}
    if "block" not in actions or "true" not in active or "in" not in dirs:
        return False
    apps = [v.replace("/", "\\").lower() for v in fields.get("app", ())]
    if not any(app == BACKEND_EXE or app.endswith("\\" + BACKEND_EXE) for app in apps):
        return False
    profiles = {v.lower() for v in fields.get("profile", ())}
    return not profiles or "private" in profiles or "any" in profiles


def _rule_fields(rule_spec: str) -> dict[str, list[str]]:
    fields: dict[str, list[str]] = {}
    for token in rule_spec.split("|"):
        if "=" not in token:
            continue
        key, value = token.split("=", 1)
        fields.setdefault(key.strip().lower(), []).append(value.strip())
    return fields


def _valid_allow_rule(rule_spec: str, name: str, protocol: str, port: int | None) -> bool:
    fields = _rule_fields(rule_spec)
    if fields.get("name") != [name]:
        return False
    if fields.get("action") != ["Allow"] or fields.get("active") != ["TRUE"]:
        return False
    if fields.get("dir") != ["In"] or fields.get("protocol") != [protocol]:
        return False
    if fields.get("profile") != ["Private"]:
        return False
    if port is not None and fields.get("lport") != [str(port)]:
        return False
    return fields.get("ra4") == ["LocalSubnet"] and fields.get("ra6") == ["LocalSubnet"]


def _configured_allow_rules_exist(rules: list[str], port: int | None) -> bool:
    expected = (
        (RULE_NAME, "6"),
        (DISCOVERY_RULE_NAME, "17"),
    )
    for name, protocol in expected:
        matching = [spec for spec in rules if _rule_fields(spec).get("name") == [name]]
        if not matching or not all(
            _valid_allow_rule(spec, name, protocol, port) for spec in matching
        ):
            return False
    return True


def _blocking_backend_rule_exists(rules: list[str] | None = None) -> bool:
    if rules is None:
        rules = _iter_firewall_rule_strings()
    if not rules:
        return False
    return any(_is_blocking_backend_rule(spec) for spec in rules)


def rule_exists(port: int | None = None) -> bool | None:
    if not supported():
        return None
    presence = (_named_rule_exists(RULE_NAME), _named_rule_exists(DISCOVERY_RULE_NAME))
    if None in presence:
        return None
    if not all(presence):
        return False
    rules = _iter_firewall_rule_strings()
    if rules is None:
        return True
    return not _blocking_backend_rule_exists(rules) and _configured_allow_rules_exist(rules, port)


def delete_rule_args(name: str) -> list[str]:
    return ["advfirewall", "firewall", "delete", "rule", f"name={name}"]


def add_rule_args(port: int) -> list[str]:
    return [
        "advfirewall", "firewall", "add", "rule", f"name={RULE_NAME}",
        "dir=in", "action=allow", "protocol=TCP", f"localport={port}",
        "profile=private", "remoteip=localsubnet",
    ]  # fmt: skip


def discovery_rule_args(port: int) -> list[str]:
    return [
        "advfirewall", "firewall", "add", "rule", f"name={DISCOVERY_RULE_NAME}",
        "dir=in", "action=allow", "protocol=UDP", f"localport={port}",
        "profile=private", "remoteip=localsubnet",
    ]  # fmt: skip


def _quote_args(args: list[str]) -> str:
    return " ".join("'" + arg.replace("'", "''") + "'" for arg in args)


def add_rule(port: int) -> dict:
    """Fordert per UAC Administratorrechte an und legt die Regeln sauber neu an."""
    if not supported():
        return {"ok": False, "error": "nur_windows"}
    commands = ["$ruleErrors = 0"]
    for existing_name in (RULE_NAME, DISCOVERY_RULE_NAME, LEGACY_RULE_NAME):
        commands.append(f"& netsh {_quote_args(delete_rule_args(existing_name))} *> $null")
    commands.append(
        "Get-NetFirewallApplicationFilter -ErrorAction SilentlyContinue | "
        f"Where-Object {{ $_.Program -like '*\\{BACKEND_EXE}' -or $_.Program -eq '{BACKEND_EXE}' }} | "
        "Get-NetFirewallRule -ErrorAction SilentlyContinue | "
        "Where-Object { $_.Direction -eq 'Inbound' -and $_.Action -eq 'Block' } | "
        "Remove-NetFirewallRule -ErrorAction SilentlyContinue"
    )
    for args in (add_rule_args(port), discovery_rule_args(port)):
        commands.extend(
            (f"& netsh {_quote_args(args)}", "if ($LASTEXITCODE -ne 0) { $ruleErrors++ }")
        )
    commands.append("exit $ruleErrors")
    encoded = base64.b64encode("\n".join(commands).encode("utf-16le")).decode("ascii")
    ps = (
        "$process = Start-Process -FilePath powershell "
        f"-ArgumentList '-NoProfile -EncodedCommand {encoded}' -Verb RunAs -Wait -PassThru; "
        "exit $process.ExitCode"
    )
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps],
            timeout=120,
            creationflags=_NO_WINDOW,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return {"ok": False, "error": "nicht_gestartet"}
    if result.returncode != 0:
        return {"ok": False, "error": "regel_fehlgeschlagen"}
    return {"ok": bool(rule_exists(port))}
