"""Meta Ads Acquisition Engine: deterministic specs from @adrianowhoscale (2026-12-29). No LLM, no network, no ad spend."""
from __future__ import annotations

import argparse
import json
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml

from . import paths

SCHEMA_BRIEF = "simplicio.ads-engine-brief/v1"
SCHEMA_VALIDATE = "simplicio.ads-engine-validate/v1"
SCHEMA_MATRIX = "simplicio.ads-engine-matrix/v1"
SCHEMA_CLONE = "simplicio.ads-engine-clone-plan/v1"
SCHEMA_RESEARCH_PROMPT = "simplicio.ads-engine-research-prompt/v1"

AWARENESS_LEVELS = frozenset({
    "unaware", "problem-aware", "solution-aware", "product-aware", "most-aware",
})
LADDER_ENTRADA = frozenset({"free", "low-ticket", "mid-ticket", "high-ticket", "done-for-you"})
FUNNEL_TYPES = frozenset({"evergreen", "launch"})
ANCHORS = frozenset({"price-anchor", "proof-anchor"})
CHECKLIST_STAGES = frozenset({"landing-page", "research", "post-optin", "pre-launch"})
PILLAR_READ_CMDS = frozenset({"pillars", "hooks", "formats", "funnels", "ladder"})

AVATAR_KEYS = ("quem", "querem", "impedimentos", "crencas", "tentativas")


class AdsEngineError(Exception):
    pass


def _base(data: Path | None = None) -> Path:
    return (data or paths.data_dir()) / "ads_engine"


def _json(name: str, data: Path | None = None) -> dict:
    return json.loads((_base(data) / name).read_text(encoding="utf8"))


def _text(name: str, data: Path | None = None) -> str:
    return (_base(data) / name).read_text(encoding="utf8").strip()


def pillars_doc(data: Path | None = None) -> dict:
    return _json("pillars.json", data)


def hooks_doc(data: Path | None = None) -> dict:
    return _json("hooks.json", data)


def hooks_list(data: Path | None = None) -> list[dict]:
    return hooks_doc(data)["arquetipos"]


def formats_doc(data: Path | None = None) -> dict:
    return _json("formats.json", data)


def formats_list(data: Path | None = None) -> list[dict]:
    return formats_doc(data)["formatos"]


def funnels_doc(data: Path | None = None) -> dict:
    return _json("funnels.json", data)


def value_ladder_doc(data: Path | None = None) -> dict:
    return _json("value_ladder.json", data)


def testing_doc(data: Path | None = None) -> dict:
    return _json("testing.json", data)


def cloning_doc(data: Path | None = None) -> dict:
    return _json("cloning.json", data)


def checklists_doc(data: Path | None = None) -> dict:
    return _json("checklists.json", data)


def checklist(stage: str, data: Path | None = None) -> list[str]:
    doc = checklists_doc(data)
    if stage not in doc:
        raise AdsEngineError(f"estágio desconhecido: {stage} (use: {', '.join(sorted(CHECKLIST_STAGES))})")
    return list(doc[stage])


def read_spec(cmd: str, data: Path | None = None) -> dict:
    if cmd == "pillars":
        return pillars_doc(data)
    if cmd == "hooks":
        return hooks_doc(data)
    if cmd == "formats":
        return formats_doc(data)
    if cmd == "funnels":
        return funnels_doc(data)
    if cmd == "ladder":
        return value_ladder_doc(data)
    raise AdsEngineError(f"comando de spec desconhecido: {cmd}")


def brief_template(data: Path | None = None) -> str:
    return (_base(data) / "brief-template.yaml").read_text(encoding="utf8")


def load_brief(path: str | Path) -> dict:
    p = Path(path)
    if not p.is_file():
        raise AdsEngineError(f"brief não encontrado: {path}")
    raw = yaml.safe_load(p.read_text(encoding="utf8"))
    if not isinstance(raw, dict):
        raise AdsEngineError("brief deve ser um documento YAML com mapeamento na raiz")
    return raw


def _non_empty(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def _count_watchlist(wl: dict) -> int:
    total = 0
    for key in ("diretos", "adjacentes", "referencia"):
        items = wl.get(key) or []
        if isinstance(items, list):
            total += len(items)
    return total


def _formats_without_face(fmt_ids: list[str], data: Path | None = None) -> int:
    by_id = {f["id"]: f for f in formats_list(data)}
    n = 0
    for fid in fmt_ids:
        f = by_id.get(fid)
        if f and not f.get("face_obrigatorio"):
            n += 1
    return n


def validate_brief(doc: dict, data: Path | None = None) -> dict:
    erros: list[str] = []
    avisos: list[str] = []

    if doc.get("schema") != SCHEMA_BRIEF:
        avisos.append(f"schema recomendado: {SCHEMA_BRIEF}")

    avatar = doc.get("avatar") or {}
    if not isinstance(avatar, dict):
        erros.append("avatar deve ser um mapeamento com as cinco perguntas")
    else:
        for key in AVATAR_KEYS:
            if not _non_empty(avatar.get(key, "")):
                erros.append(f"avatar.{key} obrigatório (pergunta do framework de 5)")

    nivel = doc.get("awareness_level")
    if nivel not in AWARENESS_LEVELS:
        erros.append(f"awareness_level inválido: {nivel!r} (use: {', '.join(sorted(AWARENESS_LEVELS))})")

    ladder = doc.get("value_ladder") or {}
    entrada = ladder.get("entrada") if isinstance(ladder, dict) else None
    if entrada not in LADDER_ENTRADA:
        erros.append(f"value_ladder.entrada inválido: {entrada!r}")

    offer = doc.get("offer") or {}
    if not isinstance(offer, dict):
        erros.append("offer deve ser um mapeamento")
    else:
        if not _non_empty(offer.get("descricao", "")):
            erros.append("offer.descricao obrigatória")
        anchor = offer.get("anchor")
        if anchor not in ANCHORS:
            erros.append(f"offer.anchor deve ser price-anchor ou proof-anchor (veio {anchor!r})")
        if not _non_empty(offer.get("anchor_detalhe", "")):
            erros.append("offer.anchor_detalhe obrigatório (preço de referência ou prova da coleta)")

    funnel = doc.get("funnel") or {}
    if not isinstance(funnel, dict):
        erros.append("funnel deve ser um mapeamento")
    else:
        tipo = funnel.get("tipo")
        if tipo not in FUNNEL_TYPES:
            erros.append(f"funnel.tipo deve ser evergreen ou launch (veio {tipo!r})")

    wl = doc.get("watchlist") or {}
    if not isinstance(wl, dict):
        erros.append("watchlist deve ser um mapeamento com diretos, adjacentes, referencia")
    else:
        n = _count_watchlist(wl)
        if n < 3:
            avisos.append(f"watchlist tem {n} entradas; a spec recomenda 20–30 anunciantes")

    angles = doc.get("angles") or []
    if not isinstance(angles, list) or len(angles) < 1:
        erros.append("angles: informe ao menos um ângulo (ex.: time, money, freedom)")

    if not _non_empty(doc.get("objection_preemption", "")):
        erros.append("objection_preemption obrigatório (objeção nomeada na linha 1)")

    formats_planned = doc.get("formats_planned") or []
    if not isinstance(formats_planned, list):
        erros.append("formats_planned deve ser uma lista")
    else:
        if len(formats_planned) < 3:
            erros.append("formats_planned: teste pelo menos 3 formatos")
        if _formats_without_face(formats_planned, data) < 1:
            erros.append("formats_planned: inclua pelo menos 1 formato sem rosto (ex.: static-image, native-non-ad)")

    post = doc.get("post_optin") or {}
    if not isinstance(post, dict):
        erros.append("post_optin deve ser um mapeamento")
    else:
        for key in ("thank_you_page", "reminders", "show_up_rate", "follow_ups"):
            if post.get(key) is not True:
                erros.append(f"post_optin.{key} deve ser true (checklist pós-opt-in)")

    return {
        "schema": SCHEMA_VALIDATE,
        "ok": not erros,
        "erros": erros,
        "avisos": avisos,
    }


def init_brief(dest: str | Path, data: Path | None = None) -> dict:
    """Write brief-template.yaml to dest (file or directory)."""
    p = Path(dest)
    if p.suffix in (".yaml", ".yml"):
        out = p
    elif p.exists() and p.is_dir():
        out = p / "ads-engine-brief.yaml"
    elif p.suffix == "":
        p.mkdir(parents=True, exist_ok=True)
        out = p / "ads-engine-brief.yaml"
    else:
        out = p.with_suffix(".yaml")
    if out.exists():
        raise AdsEngineError(f"arquivo já existe: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    texto = brief_template(data)
    out.write_text(texto, encoding="utf8")
    return {"schema": SCHEMA_BRIEF, "path": str(out.resolve()), "criado": True}


def generate_matrix(doc: dict, data: Path | None = None) -> dict:
    v = validate_brief(doc, data)
    if not v["ok"]:
        raise AdsEngineError("brief inválido para matriz: " + "; ".join(v["erros"]))

    testing = testing_doc(data)
    hooks = hooks_list(data)
    hook_ids = [h["id"] for h in hooks]
    angles = list(doc.get("angles") or testing["angulos_padrao"])
    formats_planned = list(doc.get("formats_planned") or [])
    offer_entrada = (doc.get("value_ladder") or {}).get("entrada", "free")

    baseline_hook = hook_ids[0]
    baseline_format = formats_planned[0] if formats_planned else "face-to-camera"
    baseline_angle = angles[0]

    fases: list[dict] = []
    ordem = testing["variaveis_ordem"]

    for var in ordem:
        vid = var["id"]
        testes: list[dict] = []
        if vid == "angle":
            for ang in angles:
                testes.append({
                    "angle": ang,
                    "hook": baseline_hook,
                    "format": baseline_format,
                    "offer": offer_entrada,
                    "nota": "Fase ângulo: demais variáveis no baseline.",
                })
        elif vid == "hook":
            for hid in hook_ids:
                testes.append({
                    "angle": baseline_angle,
                    "hook": hid,
                    "format": baseline_format,
                    "offer": offer_entrada,
                    "nota": "Fase gancho: use o ângulo vencedor da fase anterior no campo angle.",
                })
        elif vid == "format":
            for fid in formats_planned:
                testes.append({
                    "angle": baseline_angle,
                    "hook": baseline_hook,
                    "format": fid,
                    "offer": offer_entrada,
                    "nota": "Fase formato: use ângulo e gancho vencedores.",
                })
        elif vid == "offer":
            for off in ("free", "low-ticket"):
                testes.append({
                    "angle": baseline_angle,
                    "hook": baseline_hook,
                    "format": baseline_format,
                    "offer": off,
                    "nota": "Fase oferta: topo de funil grátis vs low-ticket.",
                })
        fases.append({"variavel": vid, "nome": var["nome"], "testes": testes})

    total = sum(len(f["testes"]) for f in fases)
    return {
        "schema": SCHEMA_MATRIX,
        "ordem": [v["id"] for v in ordem],
        "baseline": {
            "angle": baseline_angle,
            "hook": baseline_hook,
            "format": baseline_format,
            "offer": offer_entrada,
        },
        "fases": fases,
        "total_celulas": total,
        "regra": testing["regra"],
    }


def load_winner(path: str | Path) -> dict:
    p = Path(path)
    if not p.is_file():
        raise AdsEngineError(f"winner spec não encontrado: {path}")
    raw = yaml.safe_load(p.read_text(encoding="utf8"))
    if not isinstance(raw, dict):
        raise AdsEngineError("winner spec deve ser YAML com mapeamento na raiz")
    return raw


def clone_plan(winner: dict, count: int = 20, data: Path | None = None) -> dict:
    doc = cloning_doc(data)
    lo, hi = doc["meta_variantes"]["min"], doc["meta_variantes"]["max"]
    if count < lo or count > hi:
        raise AdsEngineError(f"--count deve estar entre {lo} e {hi}")

    hooks = hooks_list(data)
    formats = formats_list(data)
    eixos = doc["eixos"]
    base_angle = winner.get("angle") or "freedom"
    base_format = winner.get("format") or "face-to-camera"
    base_hook = winner.get("hook") or hooks[0]["id"]
    base_person = winner.get("person") or "founder"
    base_avatar = winner.get("avatar_id") or "primary"

    variantes: list[dict] = []
    n_eixos = len(eixos)
    for i in range(count):
        eixo = eixos[i % n_eixos]
        eid = eixo["id"]
        if eid == "iterate-hooks":
            h = hooks[(i // n_eixos) % len(hooks)]
            variantes.append({
                "id": f"v{i + 1:02d}",
                "eixo": eid,
                "hook": h["id"],
                "format": base_format,
                "person": base_person,
                "avatar_id": base_avatar,
                "angle": base_angle,
                "acao": f"Mesmo corpo; gancho arquétipo «{h['nome']}».",
            })
        elif eid == "change-format":
            f = formats[(i // n_eixos) % len(formats)]
            variantes.append({
                "id": f"v{i + 1:02d}",
                "eixo": eid,
                "hook": base_hook,
                "format": f["id"],
                "person": base_person,
                "avatar_id": base_avatar,
                "angle": base_angle,
                "acao": f"Reformatar como «{f['nome']}».",
            })
        elif eid == "change-person":
            people = ("founder", "client", "team_member", "creator_partner")
            person = people[(i // n_eixos) % len(people)]
            variantes.append({
                "id": f"v{i + 1:02d}",
                "eixo": eid,
                "hook": base_hook,
                "format": base_format,
                "person": person,
                "avatar_id": base_avatar,
                "angle": base_angle,
                "acao": f"Trocar apresentador para {person}.",
            })
        else:
            avatars = ("primary", "secondary", "adjacent_segment")
            av = avatars[(i // n_eixos) % len(avatars)]
            variantes.append({
                "id": f"v{i + 1:02d}",
                "eixo": eid,
                "hook": base_hook,
                "format": base_format,
                "person": base_person,
                "avatar_id": av,
                "angle": base_angle,
                "acao": f"Adaptar o mesmo ângulo ao sub-avatar {av}.",
            })

    return {
        "schema": SCHEMA_CLONE,
        "winner_baseline": deepcopy(winner),
        "count": count,
        "eixos": [e["id"] for e in eixos],
        "variantes": variantes,
    }


def _avatar_resumo(doc: dict) -> str:
    a = doc.get("avatar") or {}
    parts = [f"{k}: {a.get(k, '')}" for k in AVATAR_KEYS if _non_empty(a.get(k, ""))]
    return "; ".join(parts)


def research_prompt(doc: dict, advertisers: int = 5, data: Path | None = None) -> dict:
    tpl = _text("research_prompt_template.txt", data)
    if advertisers < 1:
        raise AdsEngineError("--advertisers deve ser >= 1")
    offer = doc.get("offer") or {}
    oferta = offer.get("descricao", "")
    if offer.get("anchor_detalhe"):
        oferta = f"{oferta} (anchor: {offer.get('anchor')}: {offer.get('anchor_detalhe')})"
    texto = tpl.format(
        advertiser_count=advertisers,
        avatar_resumo=_avatar_resumo(doc) or "(preencha o avatar no brief)",
        oferta_resumo=oferta or "(preencha offer.descricao no brief)",
    )
    return {
        "schema": SCHEMA_RESEARCH_PROMPT,
        "advertisers": advertisers,
        "prompt": texto,
        "nota": "Texto para um LLM ou analista fora do motor; o CLI não chama modelo.",
    }


def run_ads_engine(args: list[str]) -> int:
    ap = argparse.ArgumentParser(
        prog="simplicio-video ads-engine",
        description="Meta Ads Acquisition Engine (@adrianowhoscale): specs, brief, matriz, clone e checklists. Sem modelo, sem rede, sem gasto.",
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    for nome in sorted(PILLAR_READ_CMDS):
        p = sub.add_parser(nome, help=f"spec determinística: {nome}")
        p.add_argument("--json", action="store_true")

    init_p = sub.add_parser("init", help="cria ads-engine-brief.yaml")
    init_p.add_argument("dest", help="arquivo .yaml ou pasta")
    init_p.add_argument("--json", action="store_true")

    val_p = sub.add_parser("validate", help="valida um brief YAML")
    val_p.add_argument("brief")
    val_p.add_argument("--json", action="store_true")

    mat_p = sub.add_parser("matrix", help="matriz de teste single-variable")
    mat_p.add_argument("brief")
    mat_p.add_argument("--json", action="store_true")

    cl_p = sub.add_parser("clone-plan", help="plano de 20–30 variantes a partir de um vencedor")
    cl_p.add_argument("winner_spec", help="YAML do criativo vencedor")
    cl_p.add_argument("--count", type=int, default=20)
    cl_p.add_argument("--json", action="store_true")

    rp_p = sub.add_parser("research-prompt", help="prompt Seção IX preenchido com avatar e oferta")
    rp_p.add_argument("brief")
    rp_p.add_argument("--advertisers", type=int, default=5)
    rp_p.add_argument("--json", action="store_true")

    ch_p = sub.add_parser("checklist", help="checklist por estágio")
    ch_p.add_argument("stage", choices=sorted(CHECKLIST_STAGES))
    ch_p.add_argument("--json", action="store_true")

    a = ap.parse_args(args)

    def _print_json(obj: Any) -> None:
        print(json.dumps(obj, indent=2, ensure_ascii=False))

    try:
        if a.cmd in PILLAR_READ_CMDS:
            doc = read_spec(a.cmd)
            if a.json:
                _print_json(doc)
            else:
                if a.cmd == "pillars":
                    for p in doc["pilares"]:
                        print(f"{p['secao']}. {p['nome']} ({p['id']})")
                elif a.cmd == "hooks":
                    for h in doc["arquetipos"]:
                        print(f"{h['id']:20s} {h['nome']}")
                elif a.cmd == "formats":
                    for f in doc["formatos"]:
                        face = "face" if f.get("face_obrigatorio") else "no-face"
                        print(f"{f['id']:22s} {face:8s} {f['nome']}")
                elif a.cmd == "funnels":
                    for fam in doc["familias"]:
                        print(f"{fam['id']:10s} {fam['nome']}")
                elif a.cmd == "ladder":
                    for d in doc["degraus"]:
                        print(f"{d['id']:14s} {d['nome']}")
            return 0

        if a.cmd == "init":
            r = init_brief(a.dest)
            if a.json:
                _print_json(r)
            else:
                print(r["path"])
            return 0

        if a.cmd == "validate":
            doc = load_brief(a.brief)
            r = validate_brief(doc)
            if a.json:
                _print_json(r)
            elif r["ok"]:
                print("ok")
                for av in r["avisos"]:
                    print(f"aviso: {av}", file=sys.stderr)
            else:
                for e in r["erros"]:
                    print(f"ads-engine: {e}", file=sys.stderr)
            return 0 if r["ok"] else 1

        if a.cmd == "matrix":
            doc = load_brief(a.brief)
            r = generate_matrix(doc)
            if a.json:
                _print_json(r)
            else:
                print(f"fases: {len(r['fases'])}, células: {r['total_celulas']}")
            return 0

        if a.cmd == "clone-plan":
            winner = load_winner(a.winner_spec)
            r = clone_plan(winner, count=a.count)
            if a.json:
                _print_json(r)
            else:
                print(f"variantes: {r['count']}")
            return 0

        if a.cmd == "research-prompt":
            doc = load_brief(a.brief)
            r = research_prompt(doc, advertisers=a.advertisers)
            if a.json:
                _print_json(r)
            else:
                print(r["prompt"])
            return 0

        if a.cmd == "checklist":
            items = checklist(a.stage)
            if a.json:
                _print_json(items)
            else:
                for i, item in enumerate(items, 1):
                    print(f"  {i}. {item}")
            return 0

    except AdsEngineError as e:
        print(f"ads-engine: {e}", file=sys.stderr)
        return 1

    raise AdsEngineError(f"comando desconhecido: {a.cmd}")