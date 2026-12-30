"""Novelinha multi-episode series: init, prompt, audit, to-drama integration with drama validate."""
from __future__ import annotations

import json

import pytest

from simplicio_video import cli, drama, mcp_server, novelinha


def _valid_episode_doc(*, n_cuts: int = 12) -> dict:
    """Episode with ~84s total (12 x 7s), passing default audit when still/scores set."""
    doc = novelinha.default_episode_doc(
        serie="teste",
        episodio=1,
        titulo="Teste",
        formato="cartoon-drama",
    )
    partes = [p["id"] for p in drama.anatomy_parts()]
    cortes = []
    for i in range(n_cuts):
        parte = partes[i % len(partes)]
        cortes.append(
            {
                "id": f"c{i + 1:02d}",
                "parte_drama": parte,
                "duracao_s": 7,
                "tags": ["@protagonista"],
                "cenario": "@sala",
                "acao": f"Ação física número {i + 1} no cenário.",
                "fala": "Fala neutra sem oferta.",
                "sfx": "",
                "texto_tela": "",
                "still_aprovado": True,
                "vision_audit_score": 80,
                "efeitos_proibidos": [],
                "flashback": i == 0,
            }
        )
    doc["personagens"]["@protagonista"]["descricao_verbatim"] = (
        "Mulher 30 anos, cabelo castanho curto, blusa verde, saia jeans."
    )
    doc["cenarios"]["@sala"] = "Sala de estar compacta, sofá bege, luz de tarde."
    doc["cortes"] = cortes
    return doc


@pytest.fixture
def ep_dir(tmp_path):
    d = tmp_path / "serie" / "ep01"
    d.mkdir(parents=True)
    doc = _valid_episode_doc()
    (d / "novelinha.json").write_text(json.dumps(doc, indent=2), encoding="utf8")
    return d


def test_init_creates_episode_folders(tmp_path):
    root = tmp_path / "minha-serie"
    doc = novelinha.init_series(root, episodios=3, titulo="Série X", formato="cartoon-drama")
    assert doc["episodios"] == 3
    for n in (1, 2, 3):
        ep = root / f"ep{n:02d}"
        assert (ep / "novelinha.json").is_file()
        assert (ep / "storyboard.md").is_file()
        assert (ep / "checklist.md").is_file()
        loaded = json.loads((ep / "novelinha.json").read_text(encoding="utf8"))
        assert loaded["schema"] == novelinha.SCHEMA_EPISODE
        assert loaded["episodio"] == n


def test_init_refuses_non_empty_dir(tmp_path):
    root = tmp_path / "x"
    root.mkdir()
    (root / "foo.txt").write_text("x", encoding="utf8")
    with pytest.raises(novelinha.NovelinhaError, match="não vazia"):
        novelinha.init_series(root, titulo="x")


def test_prompt_injects_verbatim(ep_dir):
    doc = novelinha.build_prompt(ep_dir, "c01")
    assert doc["schema"] == novelinha.SCHEMA_PROMPT
    assert "cabelo castanho curto" in doc["prompt"]
    assert "Sala de estar compacta" in doc["prompt"]
    assert "LOOKBOOK" in doc["prompt"]
    assert doc["prompt"].count("Mulher 30 anos") == 1


def test_prompt_fails_on_missing_character(ep_dir):
    data = novelinha.load_episode(ep_dir)
    data["cortes"][0]["tags"] = ["@fantasma"]
    (ep_dir / "novelinha.json").write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(novelinha.NovelinhaError, match="fantasma"):
        novelinha.build_prompt(ep_dir, "c01")


def test_audit_passes_valid_episode(ep_dir):
    r = novelinha.audit_episode(ep_dir)
    assert r["ok"] is True
    assert r["schema"] == novelinha.SCHEMA_AUDIT


def test_audit_fails_duration_per_cut(ep_dir):
    data = novelinha.load_episode(ep_dir)
    data["cortes"][0]["duracao_s"] = 2
    (ep_dir / "novelinha.json").write_text(json.dumps(data), encoding="utf8")
    r = novelinha.audit_episode(ep_dir)
    assert r["ok"] is False
    assert any(x["id"] == "duracao_corte" and not x["ok"] for x in r["regras"])


def test_audit_fails_total_duration(ep_dir):
    data = novelinha.load_episode(ep_dir)
    data["cortes"] = data["cortes"][:2]
    (ep_dir / "novelinha.json").write_text(json.dumps(data), encoding="utf8")
    r = novelinha.audit_episode(ep_dir)
    assert r["ok"] is False
    assert any(x["id"] == "duracao_episodio" and not x["ok"] for x in r["regras"])


def test_audit_fails_still_and_vision(ep_dir):
    data = novelinha.load_episode(ep_dir)
    data["cortes"][0]["still_aprovado"] = False
    data["cortes"][0]["vision_audit_score"] = 50
    (ep_dir / "novelinha.json").write_text(json.dumps(data), encoding="utf8")
    r = novelinha.audit_episode(ep_dir)
    assert r["ok"] is False
    assert any(x["id"] == "still_e_vision" and not x["ok"] for x in r["regras"])


def test_audit_fails_proibicoes_in_action(ep_dir):
    data = novelinha.load_episode(ep_dir)
    data["cortes"][0]["acao"] = "Ela muda de roupa na cena."
    (ep_dir / "novelinha.json").write_text(json.dumps(data), encoding="utf8")
    r = novelinha.audit_episode(ep_dir)
    assert r["ok"] is False
    assert any(x["id"] == "personagens" and not x["ok"] for x in r["regras"])


def test_audit_fails_forbidden_effects(ep_dir):
    data = novelinha.load_episode(ep_dir)
    data["cortes"][0]["acao"] = "Câmera em loop no rosto."
    (ep_dir / "novelinha.json").write_text(json.dumps(data), encoding="utf8")
    r = novelinha.audit_episode(ep_dir)
    assert r["ok"] is False
    assert any(x["id"] == "efeitos_proibidos" and not x["ok"] for x in r["regras"])


def test_audit_fails_false_promise(ep_dir):
    data = novelinha.load_episode(ep_dir)
    data["cortes"][0]["fala"] = "100% garantido em 24 horas por R$ 99"
    (ep_dir / "novelinha.json").write_text(json.dumps(data), encoding="utf8")
    r = novelinha.audit_episode(ep_dir)
    assert r["ok"] is False
    assert any(x["id"] == "sem_promessa_falsa" and not x["ok"] for x in r["regras"])


def test_audit_fails_two_flashbacks(ep_dir):
    data = novelinha.load_episode(ep_dir)
    data["cortes"][0]["flashback"] = True
    data["cortes"][1]["flashback"] = True
    (ep_dir / "novelinha.json").write_text(json.dumps(data), encoding="utf8")
    r = novelinha.audit_episode(ep_dir)
    assert r["ok"] is False
    assert any(x["id"] == "flashback_max_1" and not x["ok"] for x in r["regras"])


def test_to_drama_validates_cartoon_drama(ep_dir):
    script = novelinha.to_drama_script(ep_dir)
    v = drama.validate_script(script, formato="cartoon-drama")
    assert v["ok"] is True
    assert "[COLD OPEN]" in script
    assert "[CLOSE]" in script


def test_cli_init_and_audit_round_trip(tmp_path, capsys):
    root = tmp_path / "s"
    assert cli.main(["novelinha", "init", str(root), "--episodios", "1", "--json"]) == 0
    capsys.readouterr()
    ep = root / "ep01"
    doc = _valid_episode_doc()
    (ep / "novelinha.json").write_text(json.dumps(doc), encoding="utf8")
    assert cli.main(["novelinha", "audit", str(ep), "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["ok"] is True


def test_cli_to_drama_json(ep_dir, capsys):
    assert cli.main(["novelinha", "to-drama", str(ep_dir), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["validate"]["ok"] is True


def test_mcp_prompt_audit_to_drama(ep_dir):
    r = mcp_server.video_novelinha("prompt", ep_dir=str(ep_dir), corte_id="c01")
    assert r["ok"] is True and "prompt" in r
    r = mcp_server.video_novelinha("audit", ep_dir=str(ep_dir))
    assert r["ok"] is True and r["result"]["ok"] is True
    r = mcp_server.video_novelinha("to-drama", ep_dir=str(ep_dir))
    assert r["ok"] is True and r["validate"]["ok"] is True
    r = mcp_server.video_novelinha("init", ep_dir=str(ep_dir))
    assert r["ok"] is False and "terminal" in r["error"]