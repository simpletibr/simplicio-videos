"""Meta Ads Acquisition Engine — specs, brief, matrix, clone (deterministic, offline)."""
from __future__ import annotations

import json
import re

import pytest
import yaml

from simplicio_video import ads_engine, cli, mcp_server, paths

HOOKS = ("name-who", "paint-scene", "name-what-changed", "give-order", "lead-with-value")
FORMATS = ("face-to-camera", "static-image", "native-non-ad", "podcast-clip", "long-caption-post")


@pytest.fixture
def dados():
    base = paths.data_dir() / "ads_engine"
    return {
        "pillars": json.loads((base / "pillars.json").read_text(encoding="utf8")),
        "hooks": json.loads((base / "hooks.json").read_text(encoding="utf8")),
        "formats": json.loads((base / "formats.json").read_text(encoding="utf8")),
        "cloning": json.loads((base / "cloning.json").read_text(encoding="utf8")),
    }


def test_nove_pilares(dados):
    assert dados["pillars"]["schema"] == "simplicio.ads-engine-pillars/v1"
    assert len(dados["pillars"]["pilares"]) == 9


def test_cinco_ganchos(dados):
    assert len(dados["hooks"]["arquetipos"]) == 5
    assert {h["id"] for h in dados["hooks"]["arquetipos"]} == set(HOOKS)


def test_cinco_formatos_minimo(dados):
    assert len(dados["formats"]["formatos"]) >= 5


def test_sem_emoji_nos_dados(dados):
    texto = json.dumps(dados, ensure_ascii=False)
    assert not re.search(r"[\U0001F300-\U0001FAFF☀-➿]", texto)


@pytest.fixture
def brief_valido(tmp_path):
    doc = {
        "schema": "simplicio.ads-engine-brief/v1",
        "avatar": {
            "quem": "Coach online, 35-45, renda média",
            "querem": "Mais clientes sem depender só de indicação",
            "impedimentos": "Tempo e medo de ads",
            "crencas": "Acham que ads não funcionam no nicho",
            "tentativas": "Boost em post sem funil",
        },
        "awareness_level": "problem-aware",
        "value_ladder": {"entrada": "free"},
        "offer": {
            "descricao": "Workshop grátis de aquisição",
            "anchor": "proof-anchor",
            "anchor_detalhe": "Método usado em dezenas de turmas (coleta)",
        },
        "funnel": {"tipo": "evergreen", "destino_url": "https://example.com/ws"},
        "watchlist": {"diretos": ["a"], "adjacentes": ["b"], "referencia": ["c"]},
        "angles": ["time", "money", "freedom"],
        "objection_preemption": "Se você acha que não tem tempo, este workshop mostra o bloco de 2h à noite.",
        "formats_planned": ["face-to-camera", "static-image", "native-non-ad"],
        "post_optin": {
            "thank_you_page": True,
            "reminders": True,
            "show_up_rate": True,
            "follow_ups": True,
        },
    }
    p = tmp_path / "brief.yaml"
    p.write_text(yaml.dump(doc, allow_unicode=True), encoding="utf8")
    return p, doc


def test_validate_brief_ok(brief_valido):
    _, doc = brief_valido
    r = ads_engine.validate_brief(doc)
    assert r["ok"] is True


def test_validate_brief_falha_sem_objecao(brief_valido):
    _, doc = brief_valido
    doc = dict(doc)
    doc["objection_preemption"] = ""
    r = ads_engine.validate_brief(doc)
    assert r["ok"] is False
    assert any("objection" in e for e in r["erros"])


def test_matrix_ordem_e_celulas(brief_valido):
    _, doc = brief_valido
    r = ads_engine.generate_matrix(doc)
    assert r["schema"] == ads_engine.SCHEMA_MATRIX
    assert r["ordem"] == ["angle", "hook", "format", "offer"]
    assert r["total_celulas"] > 0
    assert len(r["fases"]) == 4


def test_clone_plan_count_e_eixos():
    winner = {"angle": "freedom", "hook": "paint-scene", "format": "face-to-camera"}
    r = ads_engine.clone_plan(winner, count=20)
    assert r["schema"] == ads_engine.SCHEMA_CLONE
    assert len(r["variantes"]) == 20
    assert set(r["eixos"]) == {"iterate-hooks", "change-format", "change-person", "change-avatar"}


def test_research_prompt_preenche_avatar(brief_valido):
    _, doc = brief_valido
    r = ads_engine.research_prompt(doc, advertisers=3)
    assert "3 advertisers" in r["prompt"]
    assert "Coach online" in r["prompt"]
    assert "Workshop grátis" in r["prompt"]


def test_cli_pillars_json(capsys):
    assert cli.main(["ads-engine", "pillars", "--json"]) == 0
    doc = json.loads(capsys.readouterr().out)
    assert len(doc["pilares"]) == 9


def test_cli_init_e_validate(brief_valido, tmp_path, capsys):
    d = tmp_path / "camp"
    assert cli.main(["ads-engine", "init", str(d), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["criado"] is True
    assert (d / "ads-engine-brief.yaml").is_file()
    # fill minimal for validate - template is empty; use brief_valido pattern
    path = d / "ads-engine-brief.yaml"
    _, doc = brief_valido
    path.write_text(yaml.dump(doc, allow_unicode=True), encoding="utf8")
    assert cli.main(["ads-engine", "validate", str(path), "--json"]) == 0


def test_mcp_pillars_e_validate(brief_valido):
    r = mcp_server.video_ads_engine("pillars")
    assert r["ok"] and len(r["spec"]["pilares"]) == 9
    _, doc = brief_valido
    r = mcp_server.video_ads_engine("validate", brief_yaml=yaml.dump(doc))
    assert r["ok"] and r["result"]["ok"] is True


def test_skill_empacotada():
    p = paths.data_dir() / "skills" / "meta-ads-engine" / "SKILL.md"
    assert p.is_file()
    texto = p.read_text(encoding="utf8")
    assert "meta-ads-engine" in texto
    assert "adrianowhoscale" in texto