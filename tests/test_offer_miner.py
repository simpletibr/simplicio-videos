from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from simplicio_video import cli, mcp_server, offer_miner, tools
from helpers import isolate_tools

SHA_PIN = "47d1243d2fa2c773c3a459b330bfad9d91621118"


@pytest.fixture(autouse=True)
def _isolated(monkeypatch, tmp_path):
    isolate_tools(monkeypatch, tmp_path, data="data", drop=("OFFER_MINER_DIR", "OFFER_MINER_DATA_DIR", "SIMPLICIO_OFFLINE"))


@pytest.fixture
def checkout(monkeypatch, tmp_path):
    d = tmp_path / "offer_miner"
    d.mkdir()
    (d / "package.json").write_text('{"name":"garimpo-de-ofertas","engines":{"node":">=22.13"}}')
    (d / "src").mkdir()
    for name in ("servidor.js", "garimpar.js", "analisar.js"):
        (d / "src" / name).write_text("// stub\n")
    skill = d / ".claude" / "skills" / "ler-ofertas"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\ndescription: test\n---\nbody\n")
    monkeypatch.setenv("OFFER_MINER_DIR", str(d))
    return d


def _fake_node_script(tmp_path: Path) -> str:
    py = tmp_path / "fake_node.py"
    py.write_text(
        "import sys\n"
        "if '--version' in sys.argv:\n"
        "    print('v22.13.0')\n"
        "    raise SystemExit(0)\n"
        "raise SystemExit(0)\n"
    )
    return str(py)


@pytest.fixture
def fake_node(monkeypatch, tmp_path):
    script = _fake_node_script(tmp_path)
    monkeypatch.setattr(offer_miner.shutil, "which", lambda _: sys.executable)
    real_check_output = subprocess.check_output

    def spoof(cmd, **kw):
        if cmd[:2] == [sys.executable, "--version"] or cmd == [sys.executable, "--version"]:
            return b"v22.13.0\n"
        return real_check_output(cmd, **kw)

    monkeypatch.setattr(offer_miner.subprocess, "check_output", spoof)

    def run_node(checkout, script, args, *, dados):
        return 0

    monkeypatch.setattr(offer_miner, "_run_node", run_node)
    return script


def test_tools_registry():
    t = tools.get("offer_miner")
    assert t.command == "offer-miner"
    assert t.ref.startswith("47d1243")
    assert t.license == "MIT"


def test_clone_offline(monkeypatch, tmp_path):
    monkeypatch.setenv("SIMPLICIO_OFFLINE", "1")
    with pytest.raises(offer_miner.OfferMinerError, match="offline"):
        offer_miner.clone_offer_miner()


def test_mine_requires_yes(checkout, fake_node):
    with pytest.raises(offer_miner.OfferMinerError, match="--yes"):
        offer_miner.run_offer_miner(["mine"])


def test_mine_offline(checkout, fake_node, monkeypatch):
    monkeypatch.setenv("SIMPLICIO_OFFLINE", "1")
    with pytest.raises(offer_miner.OfferMinerError, match="offline"):
        offer_miner.run_offer_miner(["mine", "--yes"])


def test_mine_with_yes(checkout, fake_node):
    assert offer_miner.run_offer_miner(["mine", "--yes", "5"]) == 0


def test_read_export(checkout, fake_node):
    assert offer_miner.run_offer_miner(["read", "export", "3"]) == 0


def test_status_not_installed():
    info = offer_miner.status_info()
    assert info["instalado"] is False
    assert info["schema"] == "simplicio.offer-miner-status/v1"


def test_where_needs_checkout():
    with pytest.raises(offer_miner.OfferMinerError):
        offer_miner.run_offer_miner(["where"])


def test_cli_help():
    rc = cli.main(["offer-miner", "help"])
    assert rc == 0


def test_mcp_status(checkout, monkeypatch):
    monkeypatch.setattr(offer_miner, "_commit_do_checkout", lambda _d: SHA_PIN)
    monkeypatch.setattr(tools, "effective", lambda _t: (SHA_PIN, "pin"))
    monkeypatch.setattr(offer_miner, "_node_bin", lambda: "/usr/bin/node")
    out = mcp_server.video_offer_miner("status")
    assert out["ok"] is True
    assert "garimpo-de-ofertas" in out["repo"]


def test_mcp_clone_refused():
    out = mcp_server.video_offer_miner("clone")
    assert out["ok"] is False