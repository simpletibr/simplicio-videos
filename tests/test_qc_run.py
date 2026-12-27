"""QC unificado `qc run`."""
from __future__ import annotations

import json
import subprocess

import pytest

from simplicio_video import qc


@pytest.fixture
def mini_mp4(tmp_path):
    out = tmp_path / "mini.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=1080x1920:rate=30",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=1", "-t", "1", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-c:a", "aac", str(out)],
        check=True,
    )
    return out


def test_qc_run_json(mini_mp4):
    doc = qc.qc_run(mini_mp4, 1080, 1920, 0.5)
    assert doc["schema"] == qc.SCHEMA_RUN
    assert "final" in doc["checks"]
    assert "congelado" in doc["checks"]


def test_qc_run_cli(mini_mp4, capsys):
    rc = qc.run_qc(["run", str(mini_mp4), "--json"])
    assert rc in (0, 1)
    doc = json.loads(capsys.readouterr().out)
    assert doc["schema"] == qc.SCHEMA_RUN