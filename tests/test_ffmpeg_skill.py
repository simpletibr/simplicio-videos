"""ffmpeg-skill track: pinned checkout and closed-list passthrough to the local binary (hermetic, no network)."""
from __future__ import annotations

import hashlib
import json
import re
from types import SimpleNamespace

import pytest

from helpers import isolate_tools
from simplicio_video import cli, ffmpeg_skill, mcp_server, tools

PIN = "623946d0c95a5d528abe2e83484ea9c5a111e023"
REPO = "https://github.com/kajisho5/ffmpeg-skill"
SHA64 = re.compile(r"^[0-9a-f]{64}$")
REL_SKILL = ffmpeg_skill.SKILL_REL
REL_LAUNCHER = ffmpeg_skill.LAUNCHER_REL


@pytest.fixture(autouse=True)
def _isolated(monkeypatch, tmp_path):
    isolate_tools(monkeypatch, tmp_path, drop=("FFMPEG_SKILL_DIR", "SIMPLICIO_FFMPEG_SKILL_DIR", "SIMPLICIO_FFMPEG_SKILL_REF"))


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    d = tmp_path / "ffmpeg_skill"
    (d / "skills" / "ffmpeg-skill").mkdir(parents=True)
    (d / "bin").mkdir(parents=True)
    skill = b"---\nname: ffmpeg-skill\n---\n\n# ffmpeg-skill\n"
    launcher = b"#!/usr/bin/env node\nconsole.log('fake');\n"
    (d / REL_SKILL).write_bytes(skill)
    (d / REL_LAUNCHER).write_bytes(launcher)
    monkeypatch.setenv("FFMPEG_SKILL_DIR", str(d))
    monkeypatch.setattr(ffmpeg_skill, "PINNED_SHA256", {
        REL_SKILL: hashlib.sha256(skill).hexdigest(),
        REL_LAUNCHER: hashlib.sha256(launcher).hexdigest(),
    })
    ref = tools.get("ffmpeg_skill").ref
    monkeypatch.setattr(tools, "_git", lambda *a, cwd=None: ref)
    return SimpleNamespace(dir=d.resolve(), ref=ref, skill=skill, launcher=launcher)


def test_pinned_to_v560_commit_under_mit():
    t = tools.get("ffmpeg_skill")
    assert t.kind == "git" and t.source == REPO and t.ref == PIN and t.license == "MIT"
    assert t.marker == REL_SKILL
    assert "setup" in t.note and "623946d" in t.note
    assert tools.COMMANDS["ffmpeg_skill"] == "ffmpeg-skill"


def test_registry_integrity_table_matches_checkout_files():
    assert REL_SKILL in ffmpeg_skill.PINNED_SHA256
    assert all(SHA64.match(h) for h in ffmpeg_skill.PINNED_SHA256.values())


def test_status_without_checkout(capsys):
    assert cli.main(["ffmpeg-skill", "status"]) == 0
    out = capsys.readouterr().out
    assert PIN in out and "instalado: não" in out


def test_status_with_checkout(checkout, capsys):
    assert cli.main(["ffmpeg-skill", "status"]) == 0
    out = capsys.readouterr().out
    assert "instalado: sim" in out and "diferente" not in out


def test_skill_requires_pinned_sha256(checkout, capsys):
    assert cli.main(["ffmpeg-skill", "skill"]) == 0
    assert "ffmpeg-skill" in capsys.readouterr().out


def test_skill_refuses_wrong_sha256(checkout, monkeypatch):
    (checkout.dir / REL_SKILL).write_text("tampered", encoding="utf8")
    with pytest.raises(ffmpeg_skill.FfmpegSkillError, match="sha256"):
        ffmpeg_skill.skill_info()


def test_clone_refuses_offline(monkeypatch):
    monkeypatch.setenv("SIMPLICIO_OFFLINE", "1")
    with pytest.raises(ffmpeg_skill.FfmpegSkillError, match="offline"):
        ffmpeg_skill.clone_ffmpeg_skill()


def test_run_refuses_unknown_verb(checkout):
    with pytest.raises(ffmpeg_skill.FfmpegSkillError, match="lista fechada"):
        ffmpeg_skill.run_upstream(["serve"], canal="terminal")


def test_run_refuses_setup_passthrough(checkout):
    with pytest.raises(ffmpeg_skill.FfmpegSkillError, match="terminal"):
        ffmpeg_skill.run_upstream(["setup"], canal="terminal")


def test_mcp_status_and_where(checkout):
    assert mcp_server.video_ffmpeg_skill("status")["ok"] is True
    assert mcp_server.video_ffmpeg_skill("where")["ok"] is True


def test_mcp_refuses_clone_and_setup(checkout):
    assert mcp_server.video_ffmpeg_skill("clone")["ok"] is False
    assert mcp_server.video_ffmpeg_skill("setup")["ok"] is False


def test_contract_calls_binary(checkout, monkeypatch):
    payload = {"schema": "x", "ops": []}

    def fake_spawn(d, argv, *, verb):
        assert argv[:2] == ["contract", "--json"]
        return {"rc": 0, "stdout": json.dumps(payload).encode(), "stderr": b""}

    monkeypatch.setattr(ffmpeg_skill, "_spawn", fake_spawn)
    out = ffmpeg_skill.contract_json()
    assert out["contract"] == payload


def test_help_lists_subcommands(capsys):
    assert ffmpeg_skill.run_ffmpeg_skill(["--help"]) == 0
    text = capsys.readouterr().out
    for word in ("clone", "skill", "contract", "run", "video.ffmpeg-skill"):
        assert word in text