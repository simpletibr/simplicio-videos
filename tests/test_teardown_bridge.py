"""Pontes determinísticas teardown.json → drama / formats / contract."""
from __future__ import annotations

import json

from simplicio_video import formats, teardown_bridge as br


def _mini_rel():
    return {
        "schema": "simplicio.teardown/v1",
        "alvo": {"marca": "Lovable", "dominio": "lovable.dev", "rivais": [], "pergunta": None},
        "angulos_video": [{"camada": "oferta", "angulo": "contra-promessa", "untrusted_base": "Ship faster", "tipo": "inferido"}],
        "jogadas": [{"jogada": "Test hooks", "prompt": "Write 3 hooks", "evidencia": [], "tipo": "inferido"}],
        "aviso": "untrusted",
    }


def test_drama_script_valida(tmp_path):
    p = tmp_path / "t.json"
    p.write_text(json.dumps(_mini_rel()), encoding="utf8")
    rel = br.load_report(p)
    script = br.drama_script_from_teardown(rel, formato="microdrama")
    assert "BRIEF:" in script and "[COLD OPEN]" in script
    doc = br.drama_bridge_document(rel, script, formato="microdrama")
    assert doc["schema"] == br.SCHEMA_BRIDGE_SCRIPT
    assert doc["plano_variantes"]["variantes"]


def test_formats_prompt_tem_pedido(tmp_path):
    fmt_id = formats.formatos()[0]["id"]
    p = tmp_path / "t.json"
    p.write_text(json.dumps(_mini_rel()), encoding="utf8")
    doc = br.formats_prompt_from_teardown(br.load_report(p), fmt_id, "extra copy")
    assert "prompt" in doc and len(doc["prompt"]) > 100


def test_contract_hints_e_skeleton():
    rel = _mini_rel()
    hints = br.contract_hints(rel)
    assert hints["schema"] == br.SCHEMA_CONTRACT_HINTS
    data = br.contract_from_teardown(rel, "acme", "Camp", "institucional-estetica", nome="Acme")
    assert data["cliente"]["slug"] == "acme"
    assert "teardown" in data