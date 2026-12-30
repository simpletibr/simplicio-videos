"""Multi-episode short drama series: scaffold, verbatim prompts, pre-assembly audit, drama export.

Deterministic JSON + rules only. No LLM, no network. Integrates with `drama` for script validation.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from . import drama

SCHEMA_EPISODE = "simplicio.novelinha-episode/v1"
SCHEMA_AUDIT = "simplicio.novelinha-audit/v1"
SCHEMA_PROMPT = "simplicio.novelinha-prompt/v1"
SCHEMA_INIT = "simplicio.novelinha-init/v1"

RE_TAG = re.compile(r"@([a-zA-Z][\w-]*)")
FORBIDDEN_EFFECTS = ("loop", "slow-motion", "punch-in")

PARTE_TO_SECAO = {p["id"]: p["secao_script"] for p in drama.anatomy_parts()}

DEFAULT_LOOKBOOK = {
    "formato": "9:16 vertical",
    "estilo": "3D cartoon drama, iluminação suave, texturas limpas",
    "continuidade": "mesmos modelos de personagem entre cortes; sem mudar roupa ou penteado entre shots do mesmo episódio",
    "camera": "plano médio ou close; movimento mínimo; sem zoom punch-in",
    "proibido": "loop, slow-motion, punch-in, texto de preço na tela",
}

FALSE_PROMISE_PATTERNS = (
    re.compile(r"R\$\s*\d", re.I),
    re.compile(r"\b100\s*%\s*garantid", re.I),
    re.compile(r"\bgarantid[oa]s?\b", re.I),
    re.compile(r"\bem\s+24\s+horas\b", re.I),
    re.compile(r"\bem\s+3\s+dias\b", re.I),
    re.compile(r"\bele\s+vai\s+voltar\b", re.I),
    re.compile(r"\bmoney\s+back\b", re.I),
    re.compile(r"\bguaranteed\b", re.I),
    re.compile(r"\bwithin\s+24\s+hours\b", re.I),
)

STORYBOARD_TEMPLATE = """# Storyboard — {serie} · episódio {episodio}

Preencha um bloco por corte em `novelinha.json` → `cortes[]`.

| id | parte_drama | duração | cena | ação | fala / texto_tela |
|---|---|---|---|---|---|
| c01 | cold-open | 6s | TODO | TODO | TODO |
"""

CHECKLIST_TEMPLATE = """# Checklist pré-montagem — {serie} · episódio {episodio}

- [ ] Cada personagem `@tag` tem `descricao_verbatim` fixa em `personagens`
- [ ] Cada corte: `still_aprovado: true` e `vision_audit_score` ≥ 70
- [ ] Duração por corte entre 4s e 9s; episódio total entre 75s e 90s
- [ ] No máximo 1 corte com `flashback: true`
- [ ] Sem loop, slow-motion nem punch-in
- [ ] Sem preço, garantia, prazo nem promessa falsa em `fala` ou `texto_tela`
- [ ] `simplicio-video novelinha audit {ep_dir} --json` passa
- [ ] `simplicio-video novelinha to-drama {ep_dir}` passa em `drama validate --formato cartoon-drama`
"""


class NovelinhaError(Exception):
    pass


def _normalize_tag(tag: str) -> str:
    return tag.lstrip("@").strip()


def tags_in_text(text: str) -> list[str]:
    return [_normalize_tag(m) for m in RE_TAG.findall(text or "")]


def character_tags_in_cut(cut: dict) -> list[str]:
    found: list[str] = []
    for t in cut.get("tags") or []:
        found.append(_normalize_tag(str(t)))
    for field in ("acao", "fala", "texto_tela"):
        found.extend(tags_in_text(str(cut.get(field) or "")))
    # preserve order, unique
    seen: set[str] = set()
    out: list[str] = []
    for t in found:
        if t and t not in seen:
            seen.add(t)
            out.append(t)
    return out


def scenario_tag(cut: dict) -> str | None:
    raw = cut.get("cenario")
    if raw is None or raw == "":
        return None
    return _normalize_tag(str(raw))


def default_episode_doc(*, serie: str, episodio: int, titulo: str, formato: str) -> dict:
    return {
        "schema": SCHEMA_EPISODE,
        "serie": serie,
        "episodio": episodio,
        "titulo": titulo,
        "formato": formato,
        "lookbook": dict(DEFAULT_LOOKBOOK),
        "personagens": {
            "@protagonista": {
                "nome": "TODO",
                "descricao_verbatim": "TODO descrição física fixa (cabelo, roupa, rosto, idade aparente)",
                "voz": "TODO",
                "proibicoes": ["mudar roupa", "mudar penteado"],
            },
        },
        "cenarios": {
            "@sala": "TODO descrição fixa do cenário",
        },
        "cortes": [
            {
                "id": "c01",
                "parte_drama": "cold-open",
                "duracao_s": 6,
                "tags": ["@protagonista"],
                "cenario": "@sala",
                "acao": "TODO uma ação física única",
                "fala": "",
                "sfx": "",
                "texto_tela": "",
                "still_aprovado": False,
                "vision_audit_score": 0,
                "efeitos_proibidos": list(FORBIDDEN_EFFECTS),
                "flashback": False,
            },
        ],
    }


def init_series(
    root: Path,
    *,
    episodios: int = 5,
    titulo: str,
    formato: str = "cartoon-drama",
) -> dict:
    root = root.resolve()
    if root.exists() and any(root.iterdir()):
        raise NovelinhaError(f"pasta não vazia: {root}")
    root.mkdir(parents=True, exist_ok=True)
    serie_slug = root.name
    created: list[str] = []
    for n in range(1, episodios + 1):
        ep_dir = root / f"ep{n:02d}"
        ep_dir.mkdir()
        doc = default_episode_doc(serie=serie_slug, episodio=n, titulo=titulo, formato=formato)
        (ep_dir / "novelinha.json").write_text(
            json.dumps(doc, indent=2, ensure_ascii=False) + "\n",
            encoding="utf8",
        )
        (ep_dir / "storyboard.md").write_text(
            STORYBOARD_TEMPLATE.format(serie=serie_slug, episodio=n),
            encoding="utf8",
        )
        (ep_dir / "checklist.md").write_text(
            CHECKLIST_TEMPLATE.format(serie=serie_slug, episodio=n, ep_dir=str(ep_dir)),
            encoding="utf8",
        )
        created.append(str(ep_dir))
    return {
        "schema": SCHEMA_INIT,
        "dir": str(root),
        "serie": serie_slug,
        "titulo": titulo,
        "formato": formato,
        "episodios": episodios,
        "pastas": created,
    }


def load_episode(ep_dir: Path) -> dict:
    ep_dir = ep_dir.resolve()
    path = ep_dir / "novelinha.json"
    if not path.is_file():
        raise NovelinhaError(f"novelinha.json não encontrado em {ep_dir}")
    doc = json.loads(path.read_text(encoding="utf8"))
    if doc.get("schema") != SCHEMA_EPISODE:
        raise NovelinhaError(f"schema esperado {SCHEMA_EPISODE}, veio {doc.get('schema')!r}")
    return doc


def find_cut(doc: dict, corte_id: str) -> dict:
    for c in doc.get("cortes") or []:
        if c.get("id") == corte_id:
            return c
    raise NovelinhaError(f"corte não encontrado: {corte_id}")


def _lookbook_block(lookbook: dict) -> str:
    lines = ["LOOKBOOK (fixo, não alterar):"]
    for key in sorted(lookbook):
        lines.append(f"- {key}: {lookbook[key]}")
    return "\n".join(lines)


def build_prompt(ep_dir: Path, corte_id: str) -> dict:
    doc = load_episode(ep_dir)
    cut = find_cut(doc, corte_id)
    personagens = doc.get("personagens") or {}
    cenarios = doc.get("cenarios") or {}
    lookbook = doc.get("lookbook") or {}

    char_lines: list[str] = []
    for tag in character_tags_in_cut(cut):
        key = f"@{tag}" if not tag.startswith("@") else f"@{_normalize_tag(tag)}"
        key_plain = _normalize_tag(key)
        pdata = personagens.get(key) or personagens.get(f"@{key_plain}") or personagens.get(key_plain)
        if pdata is None:
            raise NovelinhaError(f"personagem @{key_plain} referenciado no corte {corte_id} não definido em personagens")
        verbatim = (pdata.get("descricao_verbatim") or "").strip()
        if not verbatim:
            raise NovelinhaError(f"personagem @{key_plain} sem descricao_verbatim")
        char_lines.append(f"@{key_plain}: {verbatim}")

    scen_tag = scenario_tag(cut)
    scen_text = ""
    if scen_tag:
        sdata = cenarios.get(f"@{scen_tag}") or cenarios.get(scen_tag)
        if sdata is None:
            raise NovelinhaError(f"cenário @{scen_tag} referenciado no corte {corte_id} não definido em cenarios")
        scen_text = str(sdata).strip()

    acao = (cut.get("acao") or "").strip()
    if not acao:
        raise NovelinhaError(f"corte {corte_id}: acao vazia")

    parts = [
        _lookbook_block(lookbook),
        "",
        "CENÁRIO:",
        scen_text or "(sem tag de cenário)",
        "",
        "PERSONAGENS (verbatim):",
        *char_lines,
        "",
        "AÇÃO FÍSICA (uma só):",
        acao,
    ]
    fala = (cut.get("fala") or "").strip()
    if fala:
        parts.extend(["", "FALA:", fala])
    sfx = (cut.get("sfx") or "").strip()
    if sfx:
        parts.extend(["", "SFX:", sfx])
    tela = (cut.get("texto_tela") or "").strip()
    if tela:
        parts.extend(["", "TEXTO_TELA:", tela])

    prompt = "\n".join(parts).strip() + "\n"
    return {
        "schema": SCHEMA_PROMPT,
        "episodio_dir": str(ep_dir.resolve()),
        "corte_id": corte_id,
        "prompt": prompt,
    }


def _rule(id_: str, ok: bool, **extra) -> dict:
    return {"id": id_, "ok": ok, **extra}


def _text_for_false_promise(cut: dict) -> str:
    return "\n".join(
        str(cut.get(k) or "")
        for k in ("fala", "texto_tela", "acao")
    )


def _proibicao_matches(term: str, blob: str) -> bool:
    t = term.strip().lower()
    if not t:
        return False
    if t in blob:
        return True
    parts = t.split()
    if len(parts) >= 2 and parts[-1] in blob:
        head = parts[0]
        if head in blob:
            return True
        if head.endswith("ar") and len(head) > 3 and head[:-1] in blob:
            return True
        if head.endswith("ar") and head[:-2] + "a" in blob:
            return True
    return False


def _proibicao_hits(cut: dict, personagens: dict) -> list[str]:
    hits: list[str] = []
    blob = " ".join(
        [
            str(cut.get("acao") or ""),
            str(cut.get("fala") or ""),
            str(cut.get("texto_tela") or ""),
            str(cut.get("prompt") or ""),
        ]
    ).lower()
    for tag in character_tags_in_cut(cut):
        pdata = personagens.get(f"@{tag}") or personagens.get(tag) or {}
        for term in pdata.get("proibicoes") or []:
            if _proibicao_matches(str(term), blob):
                hits.append(f"@{tag}: termo proibido {term!r} em ação/fala/texto")
    return hits


def audit_episode(
    ep_dir: Path,
    *,
    corte_min_s: float = 4,
    corte_max_s: float = 9,
    ep_min_s: float = 75,
    ep_max_s: float = 90,
) -> dict:
    doc = load_episode(ep_dir)
    personagens = doc.get("personagens") or {}
    cenarios = doc.get("cenarios") or {}
    cortes = doc.get("cortes") or []
    regras: list[dict] = []
    ok_all = True

    total_s = 0.0
    flashbacks = 0
    for cut in cortes:
        cid = cut.get("id", "?")
        dur = cut.get("duracao_s")
        try:
            dur_f = float(dur)
        except (TypeError, ValueError):
            dur_f = -1
        dur_ok = corte_min_s <= dur_f <= corte_max_s
        if not dur_ok:
            ok_all = False
        regras.append(
            _rule(
                "duracao_corte",
                dur_ok,
                corte_id=cid,
                duracao_s=dur_f,
                min_s=corte_min_s,
                max_s=corte_max_s,
            )
        )
        if dur_f > 0:
            total_s += dur_f

        # personagens
        tag_ok = True
        tag_erros: list[str] = []
        for tag in character_tags_in_cut(cut):
            pdata = personagens.get(f"@{tag}") or personagens.get(tag)
            if pdata is None:
                tag_ok = False
                tag_erros.append(f"@{tag} indefinido")
                continue
            if not (pdata.get("descricao_verbatim") or "").strip():
                tag_ok = False
                tag_erros.append(f"@{tag} sem descricao_verbatim")
        proib = _proibicao_hits(cut, personagens)
        if proib:
            tag_ok = False
            tag_erros.extend(proib)
        if not tag_ok:
            ok_all = False
        regras.append(_rule("personagens", tag_ok, corte_id=cid, erros=tag_erros))

        scen = scenario_tag(cut)
        if scen:
            sok = (cenarios.get(f"@{scen}") or cenarios.get(scen)) is not None
            if not sok:
                ok_all = False
            regras.append(_rule("cenario", sok, corte_id=cid, cenario=f"@{scen}"))

        still_ok = cut.get("still_aprovado") is True
        try:
            score = float(cut.get("vision_audit_score", 0))
        except (TypeError, ValueError):
            score = 0.0
        vision_ok = still_ok and score >= 70
        if not vision_ok:
            ok_all = False
        regras.append(
            _rule(
                "still_e_vision",
                vision_ok,
                corte_id=cid,
                still_aprovado=cut.get("still_aprovado"),
                vision_audit_score=score,
            )
        )

        fx_blob = " ".join(
            [
                str(cut.get("acao") or ""),
                str(cut.get("sfx") or ""),
            ]
        ).lower()
        fx_bad = [fx for fx in FORBIDDEN_EFFECTS if fx in fx_blob]
        if cut.get("flashback"):
            flashbacks += 1
        fx_ok = not fx_bad
        if not fx_ok:
            ok_all = False
        regras.append(_rule("efeitos_proibidos", fx_ok, corte_id=cid, encontrados=fx_bad))

        fp_text = _text_for_false_promise(cut)
        fp_hits = [p.pattern for p in FALSE_PROMISE_PATTERNS if p.search(fp_text)]
        fp_ok = not fp_hits
        if not fp_ok:
            ok_all = False
        regras.append(_rule("sem_promessa_falsa", fp_ok, corte_id=cid, padroes=fp_hits))

    total_ok = ep_min_s <= total_s <= ep_max_s
    if not total_ok:
        ok_all = False
    regras.append(
        _rule(
            "duracao_episodio",
            total_ok,
            total_s=total_s,
            min_s=ep_min_s,
            max_s=ep_max_s,
        )
    )

    fb_ok = flashbacks <= 1
    if not fb_ok:
        ok_all = False
    regras.append(_rule("flashback_max_1", fb_ok, flashbacks=flashbacks))

    return {
        "schema": SCHEMA_AUDIT,
        "ok": ok_all,
        "episodio_dir": str(ep_dir.resolve()),
        "regras": regras,
    }


def _section_body(cuts: list[dict]) -> str:
    lines: list[str] = []
    for c in cuts:
        parts = []
        if c.get("acao"):
            parts.append(str(c["acao"]))
        if c.get("fala"):
            parts.append(str(c["fala"]))
        if c.get("texto_tela"):
            parts.append(f'[tela: {c["texto_tela"]}]')
        if c.get("sfx"):
            parts.append(f'[sfx: {c["sfx"]}]')
        if parts:
            lines.append(" ".join(parts))
    return "\n".join(lines).strip()


def to_drama_script(ep_dir: Path) -> str:
    doc = load_episode(ep_dir)
    serie = doc.get("serie", "serie")
    titulo = doc.get("titulo", "")
    episodio = doc.get("episodio", 1)
    cortes = doc.get("cortes") or []

    by_parte: dict[str, list[dict]] = {}
    for c in cortes:
        parte = c.get("parte_drama") or "setup"
        by_parte.setdefault(parte, []).append(c)

    order = list(PARTE_TO_SECAO.keys())
    lines = [
        f"REFERENCE: novelinha {serie} ep{episodio:02d} ({titulo})",
        "",
        f"BRIEF: formato {doc.get('formato', 'cartoon-drama')}; continuidade visual do lookbook; episódio {episodio}",
        "",
    ]
    for parte_id in order:
        secao = PARTE_TO_SECAO[parte_id]
        body = _section_body(by_parte.get(parte_id, []))
        lines.append(f"[{secao}]")
        lines.append(body if body else "(corte pendente)")
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def run_novelinha(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(
        prog="simplicio-video novelinha",
        description="Série novelinha: scaffold, prompt verbatim, auditoria pré-montagem e export drama. Sem modelo, sem rede.",
    )
    sub = ap.add_subparsers(dest="grupo", required=True)

    ini = sub.add_parser("init", help="cria ep01..epNN com novelinha.json, storyboard e checklist")
    ini.add_argument("dir", type=Path)
    ini.add_argument("--episodios", type=int, default=5)
    ini.add_argument("--titulo", default="Série novelinha")
    ini.add_argument("--formato", default="cartoon-drama")
    ini.add_argument("--json", action="store_true")

    pr = sub.add_parser("prompt", help="monta prompt de geração para um corte")
    pr.add_argument("ep_dir", type=Path)
    pr.add_argument("corte_id")
    pr.add_argument("--json", action="store_true")

    au = sub.add_parser("audit", help="checagens determinísticas pré-montagem")
    au.add_argument("ep_dir", type=Path)
    au.add_argument("--corte-min", type=float, default=4, dest="corte_min")
    au.add_argument("--corte-max", type=float, default=9, dest="corte_max")
    au.add_argument("--ep-min", type=float, default=75, dest="ep_min")
    au.add_argument("--ep-max", type=float, default=90, dest="ep_max")
    au.add_argument("--json", action="store_true")

    td = sub.add_parser("to-drama", help="exporta roteiro no formato drama")
    td.add_argument("ep_dir", type=Path)
    td.add_argument("--output", "-o", default=None)
    td.add_argument("--json", action="store_true")

    a = ap.parse_args(argv)

    def _out(obj):
        print(json.dumps(obj, indent=2, ensure_ascii=False))

    try:
        if a.grupo == "init":
            doc = init_series(
                a.dir,
                episodios=a.episodios,
                titulo=a.titulo,
                formato=a.formato,
            )
            if a.json:
                _out(doc)
            else:
                print(f"criado: {doc['dir']} ({doc['episodios']} episódios)")
            return 0

        if a.grupo == "prompt":
            doc = build_prompt(a.ep_dir, a.corte_id)
            if a.json:
                _out(doc)
            else:
                print(doc["prompt"])
            return 0

        if a.grupo == "audit":
            doc = audit_episode(
                a.ep_dir,
                corte_min_s=a.corte_min,
                corte_max_s=a.corte_max,
                ep_min_s=a.ep_min,
                ep_max_s=a.ep_max,
            )
            if a.json:
                _out(doc)
            elif doc["ok"]:
                print("ok: todas as regras passaram")
            else:
                failed = [r["id"] for r in doc["regras"] if not r["ok"]]
                print(f"novelinha audit: falhou ({len(failed)} regras)", file=sys.stderr)
                for r in doc["regras"]:
                    if not r["ok"]:
                        print(f"  - {r['id']}: {r}", file=sys.stderr)
            return 0 if doc["ok"] else 1

        if a.grupo == "to-drama":
            script = to_drama_script(a.ep_dir)
            formato = load_episode(a.ep_dir).get("formato", "cartoon-drama")
            v = drama.validate_script(script, formato=formato)
            if a.output:
                Path(a.output).write_text(script, encoding="utf8")
            payload = {"script": script, "validate": v}
            if a.json:
                _out(payload)
            else:
                print(script)
            if not v["ok"]:
                for e in v["erros"]:
                    print(f"drama: {e}", file=sys.stderr)
            return 0 if v["ok"] else 1

        raise NovelinhaError(f"grupo desconhecido: {a.grupo}")
    except NovelinhaError as e:
        print(f"novelinha: {e}", file=sys.stderr)
        return 1