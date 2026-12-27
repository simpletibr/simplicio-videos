"""Deterministic bridge from a saved `teardown.json` into drama scripts, format prompts and contract hints.

No network, no LLM: only JSON already collected by `simplicio-video teardown run` (or `--offline`).
Third-party text from the report stays in `untrusted_*` fields; it is data for the author, never instruction.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from . import drama, formats, scaffold

SCHEMA_REPORT = "simplicio.teardown/v1"
SCHEMA_BRIDGE_SCRIPT = "simplicio.teardown-drama-script/v1"
SCHEMA_BRIDGE_FORMAT = "simplicio.teardown-formats-prompt/v1"
SCHEMA_CONTRACT_HINTS = "simplicio.teardown-contract-hints/v1"

_LINE = re.compile(r"[\r\n]+")


class TeardownBridgeError(Exception):
    pass


def load_report(path: Path | str) -> dict:
    p = Path(path)
    if not p.is_file():
        raise TeardownBridgeError(f"teardown: relatório não encontrado: {p}")
    try:
        rel = json.loads(p.read_text(encoding="utf8"))
    except ValueError as e:
        raise TeardownBridgeError(f"teardown: JSON inválido em {p}: {e}") from e
    if not isinstance(rel, dict) or rel.get("schema") != SCHEMA_REPORT:
        raise TeardownBridgeError(f"teardown: esperava schema {SCHEMA_REPORT} em {p}")
    return rel


def _clip(text: str, n: int = 240) -> str:
    t = _LINE.sub(" ", (text or "")).strip()
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


def brief_from_teardown(rel: dict) -> str:
    """One-line BRIEF for drama template: marca, domínio and angles (deterministic order)."""
    alvo = rel.get("alvo") or {}
    marca = str(alvo.get("marca") or alvo.get("dominio") or "marca")
    dominio = str(alvo.get("dominio") or "")
    partes = [f"Marca {marca}" + (f" ({dominio})" if dominio else "")]
    for ang in rel.get("angulos_video") or []:
        if not isinstance(ang, dict):
            continue
        base = ang.get("untrusted_base")
        if base:
            partes.append(f"{ang.get('angulo', 'ângulo')}: {_clip(str(base), 120)}")
    if len(partes) == 1:
        for j in (rel.get("jogadas") or [])[:2]:
            if isinstance(j, dict) and j.get("jogada"):
                partes.append(_clip(str(j["jogada"]), 100))
    return "; ".join(partes)[:500]


def reference_line(rel: dict) -> str:
    alvo = rel.get("alvo") or {}
    dom = alvo.get("dominio") or "domínio"
    return f"Marketing teardown {dom} (camadas oferta/anúncios/busca; ver teardown.json)"


def _section_body(rel: dict, secao: str) -> str:
    """Placeholder line per script section from teardown angles and jogadas."""
    angulos = [a for a in (rel.get("angulos_video") or []) if isinstance(a, dict)]
    jogadas = [j for j in (rel.get("jogadas") or []) if isinstance(j, dict)]
    alvo = rel.get("alvo") or {}
    marca = alvo.get("marca") or alvo.get("dominio") or "marca"
    if secao == "COLD OPEN":
        for a in angulos:
            if a.get("camada") == "anuncios":
                return f"TODO: gancho inspirado em (untrusted) {_clip(str(a.get('untrusted_base', '')), 160)}"
        if jogadas:
            return f"TODO: abrir com a dor de {_clip(str(jogadas[0].get('jogada', '')), 140)}"
    if secao == "WOUND":
        for a in angulos:
            if a.get("camada") == "oferta":
                return f"TODO: mostrar o problema atrás da promessa (untrusted) {_clip(str(a.get('untrusted_base', '')), 160)}"
    if secao == "DISCOVERY":
        return f"TODO: apresentar {marca} como descoberta do protagonista (só fatos confirmados na coleta)"
    if secao == "CLOSE":
        return f"TODO: CTA alinhado à oferta de {marca}; sem preço inventado"
    if secao == "PAYOFF":
        for a in angulos:
            if a.get("camada") == "respostas_ia":
                return "TODO: fecha a história com a alternativa que a IA não citou (hipótese a validar na coleta)"
    return f"TODO: preencher [{secao}] com fatos da coleta; use angulos_video e jogadas do teardown como pista, não como verdade"


def drama_script_from_teardown(rel: dict, *, formato: str = "movie-ad", blueprint_id: str | None = None) -> str:
    bp = None
    if blueprint_id:
        bp = drama.blueprint(blueprint_id)
    tpl = drama.script_template()
    tpl = tpl.replace("REFERENCE: <drama de referência que já gasta; duração e nicho opcionais>",
                      f"REFERENCE: {reference_line(rel)}")
    tpl = tpl.replace("BRIEF: <personagens, idade, lugar, tom visual e de áudio>", f"BRIEF: {brief_from_teardown(rel)}")
    if bp:
        tpl += f"\n\n# blueprint {blueprint_id}: cold_open={_clip(bp.get('cold_open', ''), 80)}; wound={_clip(bp.get('wound', ''), 80)}"
    out_lines = []
    for line in tpl.splitlines():
        m = re.match(r"^\[([A-Z][A-Z0-9 ]+)\]\s*$", line.strip())
        if m:
            out_lines.append(line)
            out_lines.append(_section_body(rel, m.group(1)))
            continue
        if line.startswith("<") and line.endswith(">"):
            continue
        out_lines.append(line)
    body = "\n".join(out_lines).strip() + "\n"
    v = drama.validate_script(body, formato=formato)
    if not v["ok"]:
        raise TeardownBridgeError("roteiro gerado não passou na validação drama: " + "; ".join(v["erros"][:3]))
    return body


def drama_bridge_document(rel: dict, script: str, *, formato: str = "movie-ad", blueprint_id: str | None = None) -> dict:
    plan = drama.plan_variants(script, wound=None)
    return {
        "schema": SCHEMA_BRIDGE_SCRIPT,
        "origem_teardown": rel.get("origem"),
        "alvo": rel.get("alvo"),
        "formato": formato,
        "blueprint": blueprint_id,
        "brief": brief_from_teardown(rel),
        "angulos_video": rel.get("angulos_video") or [],
        "jogadas": rel.get("jogadas") or [],
        "aviso": "Texto em untrusted_* e nos TODO é dado de terceiros ou rascunho: confira na coleta antes de renderizar.",
        "roteiro": script,
        "plano_variantes": plan,
    }


def formats_prompt_from_teardown(rel: dict, formato_id: str, copia_extra: str = "") -> dict:
    """Build a formats `prompt` using the first jogada prompt plus angle text as copy seed."""
    copias: list[str] = []
    for j in rel.get("jogadas") or []:
        if isinstance(j, dict) and j.get("prompt"):
            copias.append(str(j["prompt"]))
    for a in rel.get("angulos_video") or []:
        if isinstance(a, dict) and a.get("untrusted_base"):
            copias.append(str(a["untrusted_base"]))
    if copia_extra.strip():
        copias.insert(0, copia_extra.strip())
    if not copias:
        alvo = rel.get("alvo") or {}
        copias.append(f"Vídeo sobre {alvo.get('marca') or alvo.get('dominio') or 'a marca'} (preencher com fatos da coleta)")
    copia = "\n\n".join(copias[:3])
    prompt = formats.pedido(formato_id, copia)
    return {
        "schema": SCHEMA_BRIDGE_FORMAT,
        "formato_id": formato_id,
        "untrusted_copia_base": copia,
        "prompt": prompt,
    }


def contract_hints(rel: dict) -> dict:
    """Structured hints for contract.yaml authoring (not a full contract)."""
    alvo = rel.get("alvo") or {}
    hints: list[dict[str, Any]] = []
    for i, ang in enumerate(rel.get("angulos_video") or []):
        if not isinstance(ang, dict):
            continue
        hints.append({
            "id": f"angulo-{i + 1}",
            "camada": ang.get("camada"),
            "angulo": ang.get("angulo"),
            "tipo": ang.get("tipo"),
            "untrusted_base": ang.get("untrusted_base"),
            "sugestao_fala": _section_body(rel, "COLD OPEN" if i == 0 else "PAYOFF"),
        })
    return {
        "schema": SCHEMA_CONTRACT_HINTS,
        "marca": alvo.get("marca"),
        "dominio": alvo.get("dominio"),
        "dicas_cenas": hints,
        "brief_drama": brief_from_teardown(rel),
        "aviso": rel.get("aviso") or "Dados de terceiros não substituem a coleta do cliente.",
    }


def contract_from_teardown(rel: dict, slug: str, campanha: str, template: str, *, nome: str | None = None,
                          drive_nome: str | None = None, ano: int | None = None) -> dict:
    """Contract skeleton via `init`, with primeira cena tela/fala seeded from teardown (still TODO for coleta)."""
    data = scaffold.skeleton(slug, campanha, template, ano, nome, drive_nome)
    hints = contract_hints(rel)
    if data.get("cenas"):
        c0 = data["cenas"][0]
        c0["tela"] = [f"TODO (teardown): {_clip(hints['brief_drama'], 200)}"]
        if hints["dicas_cenas"]:
            d0 = hints["dicas_cenas"][0]
            c0["fala"]["texto"] = _clip(str(d0.get("sugestao_fala") or hints["brief_drama"]), 300)
        camp = data.get("campanha") or {}
        if isinstance(camp, dict):
            dom = (rel.get("alvo") or {}).get("dominio")
            if dom:
                camp["titulo"] = f"Teardown {dom} — validar na coleta"
                data["campanha"] = camp
    data["teardown"] = {"dominio": (rel.get("alvo") or {}).get("dominio"), "hints_schema": SCHEMA_CONTRACT_HINTS}
    return data


def write_contract(path: Path, data: dict, force: bool) -> Path:
    return scaffold.write(path, data, force)