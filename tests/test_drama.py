"""Drama ads (Meta): anatomy, formats, checklists, script validation and revision notes — spec-driven, no LLM."""
from __future__ import annotations

import json
import re
import textwrap

import pytest

from simplicio_video import cli, drama, mcp_server, paths

PARTES = (
    "cold-open",
    "setup",
    "wound",
    "escalation",
    "discovery",
    "mechanism",
    "turn",
    "payoff",
    "close",
)
FORMATOS = ("microdrama", "movie-ad", "cartoon-drama", "text-message-drama")
BLUEPRINTS = ("skincare", "gut-health", "energy", "weight", "joints")
SECOES_SCRIPT = (
    "COLD OPEN",
    "SETUP",
    "WOUND",
    "ESCALATION",
    "DISCOVERY",
    "MECHANISM",
    "TURN",
    "PAYOFF",
    "CLOSE",
)


@pytest.fixture
def dados():
    base = paths.data_dir() / "drama"
    return {
        "anatomy": json.loads((base / "anatomy.json").read_text(encoding="utf8")),
        "formats": json.loads((base / "formats.json").read_text(encoding="utf8")),
        "checklists": json.loads((base / "checklists.json").read_text(encoding="utf8")),
        "blueprints": json.loads((base / "blueprints.json").read_text(encoding="utf8")),
        "playbook": json.loads((base / "playbook.json").read_text(encoding="utf8")),
    }


def test_anatomy_schema_e_nove_partes(dados):
    doc = dados["anatomy"]
    assert doc["schema"] == "simplicio.drama-anatomy/v1"
    assert len(doc["partes"]) == 9
    assert [p["id"] for p in doc["partes"]] == list(PARTES)


def test_cada_parte_tem_janela_objetivo_e_o_que_mata(dados):
    for p in dados["anatomy"]["partes"]:
        assert {"id", "nome", "secao_script", "objetivo", "o_que_mata"} <= set(p)
        assert p["secao_script"] in SECOES_SCRIPT
        assert isinstance(p["objetivo"], str) and p["objetivo"].strip()
        assert isinstance(p["o_que_mata"], str) and p["o_que_mata"].strip()


def test_quatro_formatos_com_duracao(dados):
    doc = dados["formats"]
    assert doc["schema"] == "simplicio.drama-formats/v1"
    assert len(doc["formatos"]) == 4
    assert {f["id"] for f in doc["formatos"]} == set(FORMATOS)


def test_checklists_submit_e_launch(dados):
    doc = dados["checklists"]
    assert doc["schema"] == "simplicio.drama-checklists/v1"
    for chave in ("antes_enviar", "antes_lancar"):
        assert len(doc[chave]) >= 5
        for item in doc[chave]:
            assert isinstance(item, str) and item.strip()


def test_cinco_blueprints_verticais(dados):
    doc = dados["blueprints"]
    assert doc["schema"] == "simplicio.drama-blueprints/v1"
    assert len(doc["presets"]) == 5
    assert {b["id"] for b in doc["presets"]} == set(BLUEPRINTS)
    for b in doc["presets"]:
        assert {"cold_open", "wound", "payoff"} <= set(b)


def test_playbook_tem_regra_de_orcamento_e_quatro_testes(dados):
    doc = dados["playbook"]
    assert doc["schema"] == "simplicio.drama-playbook/v1"
    assert doc["orcamento"]["diario_usd"] == 20
    assert doc["orcamento"]["corte_em_gasto_usd"] == 150
    assert doc["orcamento"]["meta_roas"] == "2x"
    assert len(doc["testes"]) == 4


def test_nao_ha_emoji_nos_dados(dados):
    texto = json.dumps(dados, ensure_ascii=False)
    assert not re.search(r"[\U0001F300-\U0001FAFF☀-➿]", texto)


@pytest.fixture
def script_valido(tmp_path):
    corpo = textwrap.dedent(
        """\
        REFERENCE: drama de referência que já gasta

        BRIEF: casal em seus {idade}, casa, tom natural

        [COLD OPEN]
        Ela ouve uma pergunta que não esperava.

        [SETUP]
        Casa, rotina, relação de anos.

        [WOUND]
        Cena do problema no corpo, não só na fala.

        [ESCALATION]
        O preço emocional sobe; algo está em jogo.

        [DISCOVERY]
        Amiga conta o que passou a fazer.

        [MECHANISM]
        Duas ou três razões claras do produto.

        [TURN]
        Mudança visível, óbvia sem som.

        [PAYOFF]
        A história fecha antes da oferta.

        [CLOSE]
        Produto e CTA na voz da história.
        """
    )
    p = tmp_path / "drama.txt"
    p.write_text(corpo, encoding="utf8")
    return p


def test_validate_script_aceita_estrutura_completa(script_valido):
    r = drama.validate_script(script_valido.read_text(encoding="utf8"), formato="movie-ad")
    assert r["ok"] is True
    assert r["secoes_encontradas"] == list(SECOES_SCRIPT)


def test_validate_script_falha_sem_secao(script_valido):
    texto = script_valido.read_text(encoding="utf8").replace("[MECHANISM]", "[MECANISMO]")
    r = drama.validate_script(texto, formato="movie-ad")
    assert r["ok"] is False
    assert "MECHANISM" in r["erros"][0] or "mechanism" in r["erros"][0].lower()


def test_validate_notes_aceita_linha_com_segundo_e_problema():
    notas = "second 28, she looks too young\n41s: husband's line comes in early\n"
    r = drama.validate_revision_notes(notas)
    assert r["ok"] is True and len(r["notas"]) == 2


def test_validate_notes_rejeita_nota_vaga():
    notas = "second 5, make it feel more real\nsecond 10, face inconsistent in shot 14\n"
    r = drama.validate_revision_notes(notas)
    assert r["ok"] is False
    assert any("vag" in e.lower() or "vague" in e.lower() for e in r["erros"])


def test_plan_variants_lista_quatro_formatos(script_valido):
    r = drama.plan_variants(script_valido.read_text(encoding="utf8"), wound="sleep")
    assert r["schema"] == "simplicio.drama-variants-plan/v1"
    assert len(r["variantes"]) == 4
    assert {v["formato"] for v in r["variantes"]} == set(FORMATOS)


def test_cli_drama_anatomy_list_json(capsys):
    assert cli.main(["drama", "anatomy", "list", "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert len(rows) == 9


def test_cli_drama_validate(script_valido, capsys):
    assert cli.main(["drama", "validate", str(script_valido), "--json"]) == 0
    r = json.loads(capsys.readouterr().out)
    assert r["ok"] is True


def test_cli_drama_checklist_submit(capsys):
    assert cli.main(["drama", "checklist", "submit", "--json"]) == 0
    items = json.loads(capsys.readouterr().out)
    assert len(items) >= 7


def test_mcp_drama_anatomy_e_validate(script_valido):
    r = mcp_server.video_drama("anatomy", acao="list")
    assert r["ok"] is True and len(r["items"]) == 9
    r = mcp_server.video_drama("validate", script=script_valido.read_text(encoding="utf8"))
    assert r["ok"] is True and r["result"]["ok"] is True