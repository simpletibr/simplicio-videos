"""social.plan v2: UTM, cronograma, A/B e checklist."""
from __future__ import annotations

import subprocess

import pytest

from simplicio_video import social


@pytest.fixture
def video(tmp_path):
    out = tmp_path / "v.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=1080x1920:rate=30",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=4", "-t", "4", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-c:a", "aac", str(out)],
        check=True,
    )
    return out


def test_plan_v2_utm_e_checklist(video, tmp_path, monkeypatch):
    monkeypatch.setattr(social, "_now", lambda: __import__("datetime").datetime(2026, 1, 1, tzinfo=__import__("datetime").timezone.utc))
    res = social.make_plan(
        str(video), ["instagram"],
        caption="Teste #tag",
        at="2026-01-20T09:30",
        timezone="America/Sao_Paulo",
        utm={"source": "ig", "medium": "social", "campaign": "camp"},
        variacoes_ab=[{"id": "A", "caption": "Var A"}],
        out=str(tmp_path / "p.json"),
        force=True,
        accept_unverified=True,
    )
    plan = res["plan"]
    assert plan["schema"] == social.SCHEMA_PLAN_V2
    assert plan["utm"]["campaign"] == "camp"
    assert plan["checklist_pre_postagem"]
    social.check_plan(str(tmp_path / "p.json"))