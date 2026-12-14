import base64
from subprocess import CompletedProcess

from syd import firewall


def test_firewall_status_requires_tcp_and_udp_rules(monkeypatch):
    monkeypatch.setattr(firewall, "supported", lambda: True)
    monkeypatch.setattr(firewall, "_iter_firewall_rule_strings", lambda: [])
    existing = {firewall.RULE_NAME, firewall.DISCOVERY_RULE_NAME}

    def run(args, **_):
        name = args[-1].removeprefix("name=")
        return CompletedProcess(args, 0 if name in existing else 1)

    monkeypatch.setattr(firewall.subprocess, "run", run)
    assert firewall.rule_exists() is True
    existing.remove(firewall.DISCOVERY_RULE_NAME)
    assert firewall.rule_exists() is False


def test_firewall_status_detects_competing_backend_block_rule(monkeypatch):
    monkeypatch.setattr(firewall, "supported", lambda: True)
    monkeypatch.setattr(
        firewall.subprocess,
        "run",
        lambda args, **_: CompletedProcess(args, 0),
    )
    # Public-only block rule does not block private home network
    monkeypatch.setattr(
        firewall,
        "_iter_firewall_rule_strings",
        lambda: [
            r"v2.10|Action=Block|Active=TRUE|Dir=In|Protocol=6|Profile=Public|"
            r"App=C:\Users\u\AppData\Local\Save Your Documents\backend\syd-backend.exe|Name=syd-backend.exe|"
        ],
    )
    assert firewall.rule_exists() is True

    # Private or profile-less (Any) block rule on syd-backend.exe blocks LocalSend
    monkeypatch.setattr(
        firewall,
        "_iter_firewall_rule_strings",
        lambda: [
            r"v2.10|Action=Block|Active=TRUE|Dir=In|Protocol=6|Profile=Private|"
            r"App=C:\Users\u\AppData\Local\Save Your Documents\backend\syd-backend.exe|Name=syd-backend.exe|"
        ],
    )
    assert firewall.rule_exists() is False

    monkeypatch.setattr(
        firewall,
        "_iter_firewall_rule_strings",
        lambda: [
            r"v2.10|Action=Block|Active=TRUE|Dir=In|Protocol=17|"
            r"App=C:\Program Files\Save Your Documents\syd-backend.exe|Name=syd-backend.exe|"
        ],
    )
    assert firewall.rule_exists() is False


def test_firewall_rules_allow_tcp_transfers_and_udp_discovery_on_private_profile():
    tcp = firewall.add_rule_args(53317)
    udp = firewall.discovery_rule_args(53317)

    assert "protocol=TCP" in tcp and "localport=53317" in tcp
    assert "protocol=UDP" in udp and "localport=53317" in udp
    assert "profile=private" in tcp and "profile=private" in udp
    assert "profile=any" not in tcp and "profile=any" not in udp
    assert "remoteip=localsubnet" in tcp and "remoteip=localsubnet" in udp


def test_add_rule_cleans_duplicates_and_block_rules_then_adds_both_rules(monkeypatch):
    calls = []
    monkeypatch.setattr(firewall, "supported", lambda: True)
    monkeypatch.setattr(firewall, "rule_exists", lambda: True)
    monkeypatch.setattr(
        firewall.subprocess,
        "run",
        lambda args, **_: calls.append(args) or CompletedProcess(args, 0),
    )

    assert firewall.add_rule(53317) == {"ok": True}
    assert len(calls) == 1
    command = calls[0][-1]
    encoded = command.split("-EncodedCommand ", 1)[1].split("'", 1)[0]
    script = base64.b64decode(encoded).decode("utf-16le")
    for rule_name in (
        firewall.RULE_NAME,
        firewall.DISCOVERY_RULE_NAME,
        firewall.LEGACY_RULE_NAME,
    ):
        assert f"'delete' 'rule' 'name={rule_name}'" in script
    assert "Remove-NetFirewallRule" in script
    assert "syd-backend.exe" in script
    assert "protocol=TCP" in script and "protocol=UDP" in script
    assert "profile=private" in script
    assert script.index("'delete' 'rule'") < script.index("'add' 'rule'")
    assert "-PassThru" in command and "exit $process.ExitCode" in command


def test_add_rule_reports_elevated_process_failure(monkeypatch):
    monkeypatch.setattr(firewall, "supported", lambda: True)
    monkeypatch.setattr(
        firewall.subprocess,
        "run",
        lambda args, **_: CompletedProcess(args, 1),
    )

    assert firewall.add_rule(53317) == {"ok": False, "error": "regel_fehlgeschlagen"}
