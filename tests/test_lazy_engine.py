"""Lazy Engine skill: packaging, sorteio (seed) and placar (CSV rank/update)."""
from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from simplicio_video import cli, lazy_engine, paths, skill_sync
from helpers import ROOT

BUNDLED = paths.data_dir() / "skills" / "lazy-engine"


@pytest.fixture
def skill_tmp(tmp_path):
    dest = tmp_path / "lazy-engine"
    shutil.copytree(BUNDLED, dest)
    return dest


def test_skill_no_pacote_e_no_registro():
    assert "lazy-engine" in skill_sync.SKILLS
    assert (BUNDLED / "SKILL.md").is_file()
    assert (BUNDLED / "scripts/sorteio.py").is_file()
    assert (BUNDLED / "base/verdades.csv").read_text(encoding="utf-8").startswith("id,verdade")


def test_sorteio_seed_reproduz():
    a = lazy_engine.sorteio(skill_dir=BUNDLED, seed=7)
    b = lazy_engine.sorteio(skill_dir=BUNDLED, seed=7)
    assert a == b
    assert a["schema"] == lazy_engine.SCHEMA_SORTEIO
    assert a["ponte"] in {p[0] for p in lazy_engine.PONTES}


def test_sorteio_muda_com_seed():
    a = lazy_engine.sorteio(skill_dir=BUNDLED, seed=1)
    b = lazy_engine.sorteio(skill_dir=BUNDLED, seed=2)
    assert a != b


def test_placar_rank_vazio(skill_tmp):
    doc = lazy_engine.placar_rank(skill_dir=skill_tmp)
    assert doc["total"] == 0
    assert doc["ranking"] == []


def test_placar_add_update_rank(skill_tmp):
    lazy_engine.placar_add(
        skill_dir=skill_tmp,
        row_id="A",
        verdade="preço baixo assusta",
        gasto="100",
        vendas="2",
    )
    lazy_engine.placar_add(
        skill_dir=skill_tmp,
        row_id="B",
        verdade="cobaia cara",
        gasto="50",
        vendas="5",
    )
    doc = lazy_engine.placar_rank(skill_dir=skill_tmp)
    assert doc["total"] == 2
    top = doc["ranking"][0]
    assert top["id"] == "B"
    assert top["eficiencia"] == pytest.approx(0.1)
    assert top["cpa"] == pytest.approx(10.0)

    lazy_engine.placar_update(skill_dir=skill_tmp, row_id="A", gasto="100", vendas="20")
    doc2 = lazy_engine.placar_rank(skill_dir=skill_tmp)
    assert doc2["ranking"][0]["id"] == "A"
    assert doc2["ranking"][0]["eficiencia"] == pytest.approx(0.2)


def test_cli_sorteio_json(capsys):
    rc = cli.main(["lazy-engine", "sorteio", "--seed", "99", "--json"])
    assert rc == 0
    out = capsys.readouterr().out
    data = json.loads(out)
    assert data["seed"] == 99
    assert data["fato"].get("id", "").startswith("F")


def test_cli_placar_rank(skill_tmp, capsys):
    lazy_engine.placar_add(skill_dir=skill_tmp, row_id="T1", verdade="teste")
    rc = cli.main(["lazy-engine", "--dir", str(skill_tmp), "placar", "rank", "--json"])
    assert rc == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total"] == 1


def test_script_sorteio_no_checkout(skill_tmp):
    script = skill_tmp / "scripts/sorteio.py"
    r = subprocess.run(
        [sys.executable, str(script), "--seed", "3", "--json"],
        capture_output=True,
        text=True,
        cwd=str(skill_tmp),
        timeout=30,
    )
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data["seed"] == 3


def test_verdades_csv_colunas(skill_tmp):
    path = skill_tmp / "base/verdades.csv"
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows[0] == list(lazy_engine.VERDADES_COLS)


def test_where(capsys):
    rc = cli.main(["lazy-engine", "where"])
    assert rc == 0
    out = capsys.readouterr().out.strip()
    assert "lazy-engine" in out