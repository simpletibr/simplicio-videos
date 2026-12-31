"""Run garimpo-de-ofertas upstream unit tests when the pinned checkout is present (offline)."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from simplicio_video import tools


@pytest.mark.skipif(shutil.which("node") is None, reason="node not on PATH")
def test_upstream_node_tests_when_checkout_exists(monkeypatch):
    d = tools.find("offer_miner")
    if d is None:
        pytest.skip("offer-miner checkout not installed (clone optional for CI)")
    ref = tools.pinned_ref(tools.get("offer_miner"))
    head = tools.git_head(d)
    if not head or not (head == ref or head.startswith(ref[:7])):
        pytest.skip("checkout commit differs from pin")
    env = os.environ.copy()
    env.pop("DADOS", None)
    r = subprocess.run(
        ["node", "--test", "testes/leitura.test.js"],
        cwd=d,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert r.returncode == 0, r.stdout + r.stderr