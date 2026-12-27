"""Drama ads para Meta: anatomia em nove partes, formatos, checklists, validação de roteiro e notas de revisão.

Tudo é determinístico (JSON + regras fixas). Não chama modelo nem rede.
Fonte estrutural: @CEO_Vlad, post de 2026-12-26 (https://x.com/i/status/2136936041042882965).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from . import paths

SCHEMA_VALIDATE = "simplicio.drama-script-validate/v1"
SCHEMA_NOTES = "simplicio.drama-revision-notes/v1"
SCHEMA_VARIANTS = "simplicio.drama-variants-plan/v1"

RE_SECAO = re.compile(r"^\[([A-Z][A-Z0-9 ]+)\]\s*$", re.MULTILINE)
RE_REFERENCE = re.compile(r"^REFERENCE:\s*.+", re.MULTILINE | re.IGNORECASE)
RE_BRIEF = re.compile(r"^BRIEF:\s*.+", re.MULTILINE | re.IGNORECASE)

# Uma nota: timestamp + um problema concreto (linha não vazia).
RE_NOTA_TIMESTAMP = re.compile(
    r"^\s*(?:second|segundo|sec)\s+(\d+(?:\.\d+)?)\s*[,:\-]\s*(.+)$",
    re.IGNORECASE,
)
RE_NOTA_CURTA = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*s?\s*[,:\-]\s*(.+)$", re.IGNORECASE)

VAGAS = (
    re.compile(r"make it feel more real", re.I),
    re.compile(r"mais real", re.I),
    re.compile(r"melhor(a|e)?\s+(geral|no geral)", re.I),
    re.compile(r"^fix\s+it\.?$", re.I),
    re.compile(r"^ajust(a|e)\s*$", re.I),
)

PROBLEMA_MIN_CHARS = 8


class DramaError(Exception):
    pass


def _base(data: Path | None = None) -> Path:
    return (data or paths.data_dir()) / "drama"


def _json(name: str, data: Path | None = None) -> dict:
    return json.loads((_base(data) / name).read_text(encoding="utf8"))


def anatomy_doc(data: Path | None = None) -> dict:
    return _json("anatomy.json", data)


def anatomy_parts(data: Path | None = None) -> list[dict]:
    return anatomy_doc(data)["partes"]


def part(id_: str, data: Path | None = None) -> dict:
    for p in anatomy_parts(data):
        if p["id"] == id_:
            return p
    raise DramaError(f"parte desconhecida: {id_} (use `simplicio-video drama anatomy list`)")


def formats_doc(data: Path | None = None) -> dict:
    return _json("formats.json", data)


def formats_list(data: Path | None = None) -> list[dict]:
    return formats_doc(data)["formatos"]


def format_by_id(id_: str, data: Path | None = None) -> dict:
    for f in formats_list(data):
        if f["id"] == id_:
            return f
    raise DramaError(f"formato desconhecido: {id_} (use `simplicio-video drama formats list`)")


def blueprints_doc(data: Path | None = None) -> dict:
    return _json("blueprints.json", data)


def blueprints_list(data: Path | None = None) -> list[dict]:
    return blueprints_doc(data)["presets"]


def blueprint(id_: str, data: Path | None = None) -> dict:
    for b in blueprints_list(data):
        if b["id"] == id_:
            return b
    raise DramaError(f"blueprint desconhecido: {id_} (use `simplicio-video drama blueprints list`)")


def checklists_doc(data: Path | None = None) -> dict:
    return _json("checklists.json", data)


def checklist(which: str, data: Path | None = None) -> list[str]:
    doc = checklists_doc(data)
    chave = {"submit": "antes_enviar", "launch": "antes_lancar"}.get(which, which)
    if chave not in doc:
        raise DramaError(f"checklist desconhecida: {which} (use submit ou launch)")
    return list(doc[chave])


def playbook_doc(data: Path | None = None) -> dict:
    return _json("playbook.json", data)


def script_template(data: Path | None = None) -> str:
    return (_base(data) / "script-template.md").read_text(encoding="utf8").strip()


def _secoes_no_texto(texto: str) -> list[str]:
    return RE_SECAO.findall(texto)


def _corpo_da_secao(texto: str, secao: str) -> str:
    marcador = f"[{secao}]"
    idx = texto.find(marcador)
    if idx < 0:
        return ""
    resto = texto[idx + len(marcador) :]
    m = RE_SECAO.search(resto)
    bloco = resto[: m.start()] if m else resto
    return bloco.strip()


def validate_script(texto: str, formato: str = "movie-ad", data: Path | None = None) -> dict:
    """Confere REFERENCE, BRIEF e seções obrigatórias do formato escolhido."""
    f = format_by_id(formato, data)
    obrigatorias = f["partes_obrigatorias"]
    erros: list[str] = []
    avisos: list[str] = []

    if not RE_REFERENCE.search(texto):
        erros.append("falta linha REFERENCE:")
    if not RE_BRIEF.search(texto):
        erros.append("falta linha BRIEF:")

    encontradas = _secoes_no_texto(texto)
    faltando = [s for s in obrigatorias if s not in encontradas]
    if faltando:
        erros.append(f"seções obrigatórias ausentes para {formato}: {', '.join(faltando)}")

    for sec in obrigatorias:
        corpo = _corpo_da_secao(texto, sec)
        if sec in encontradas and len(corpo.split()) < 2:
            avisos.append(f"seção [{sec}] tem pouco texto (menos de duas palavras)")

    if formato == "movie-ad" and "MECHANISM" in encontradas:
        mech = _corpo_da_secao(texto, "MECHANISM").lower()
        if "ingrediente" not in mech and "raz" not in mech and "porque" not in mech and "funciona" not in mech:
            avisos.append("MECHANISM: inclua dois ou três ingredientes ou razões explicadas")

    return {
        "schema": SCHEMA_VALIDATE,
        "ok": not erros,
        "formato": formato,
        "secoes_encontradas": encontradas,
        "secoes_obrigatorias": obrigatorias,
        "erros": erros,
        "avisos": avisos,
    }


def validate_revision_notes(texto: str) -> dict:
    """Cada linha não vazia precisa de um timestamp e um problema concreto; notas vagas são rejeitadas."""
    erros: list[str] = []
    notas: list[dict] = []
    for i, linha in enumerate(texto.splitlines(), start=1):
        bruta = linha.strip()
        if not bruta or bruta.startswith("#"):
            continue
        m = RE_NOTA_TIMESTAMP.match(bruta) or RE_NOTA_CURTA.match(bruta)
        if not m:
            erros.append(f"linha {i}: use um timestamp e um problema (ex.: second 28, rosto diferente no shot)")
            continue
        segundo = float(m.group(1))
        problema = m.group(2).strip()
        if len(problema) < PROBLEMA_MIN_CHARS:
            erros.append(f"linha {i}: problema muito curto (mínimo {PROBLEMA_MIN_CHARS} caracteres)")
            continue
        if any(p.search(problema) for p in VAGAS):
            erros.append(f"linha {i}: nota vaga demais; diga o que está errado no segundo {segundo:g}")
            continue
        notas.append({"segundo": segundo, "problema": problema, "linha": i})

    return {"schema": SCHEMA_NOTES, "ok": not erros, "notas": notas, "erros": erros}


def plan_variants(script_text: str, wound: str | None = None, data: Path | None = None) -> dict:
    """Plano determinístico para remixar um roteiro vencedor nos quatro formatos e nos testes do playbook."""
    v = validate_script(script_text, formato="movie-ad", data=data)
    if not v["ok"]:
        raise DramaError("roteiro base inválido para planejar variantes: " + "; ".join(v["erros"]))

    playbook = playbook_doc(data)
    variantes = []
    for f in formats_list(data):
        variantes.append({
            "formato": f["id"],
            "nome": f["nome"],
            "duracao_s": f["duracao_s"],
            "acao": f"Produzir o mesmo arco narrativo como {f['nome']}: {f['notas_producao']}",
            "partes_obrigatorias": f["partes_obrigatorias"],
        })

    testes = []
    for t in playbook["testes"]:
        acao = t["acao"]
        if t["id"] == "angle" and wound:
            acao = f"Ferida desta rodada: {wound}. {acao}"
        testes.append({"id": t["id"], "nome": t["nome"], "acao": acao})

    return {
        "schema": SCHEMA_VARIANTS,
        "formato_base": "movie-ad",
        "ferida_variante": wound,
        "variantes": variantes,
        "testes_playbook": testes,
        "orcamento_referencia": playbook["orcamento"],
        "sinal_refresh_ctr": playbook["sinal_refresh_ctr"],
    }


def _ler_arquivo_ou_stdin(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    p = Path(path)
    if not p.is_file():
        raise DramaError(f"arquivo não encontrado: {path}")
    return p.read_text(encoding="utf8")


def run_drama(args: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="simplicio-video drama",
                                 description="Drama ads Meta: anatomia, formatos, roteiro, checklists e plano de variantes. Sem modelo, sem rede.")
    sub = ap.add_subparsers(dest="grupo", required=True)

    ana = sub.add_parser("anatomy", help="as nove partes com tempo e anti-padrões")
    ana_sub = ana.add_subparsers(dest="acao", required=True)
    ana_l = ana_sub.add_parser("list", help="lista as partes")
    ana_l.add_argument("--json", action="store_true")
    ana_s = ana_sub.add_parser("show", help="mostra uma parte")
    ana_s.add_argument("id")
    ana_s.add_argument("--json", action="store_true")

    fmt = sub.add_parser("formats", help="microdrama, movie ad, cartoon, text message")
    fmt_sub = fmt.add_subparsers(dest="acao", required=True)
    fmt_l = fmt_sub.add_parser("list", help="lista formatos")
    fmt_l.add_argument("--json", action="store_true")
    fmt_s = fmt_sub.add_parser("show", help="mostra um formato")
    fmt_s.add_argument("id")
    fmt_s.add_argument("--json", action="store_true")

    bp = sub.add_parser("blueprints", help="cinco verticais (skincare, gut, energy, weight, joints)")
    bp_sub = bp.add_subparsers(dest="acao", required=True)
    bp_l = bp_sub.add_parser("list", help="lista presets")
    bp_l.add_argument("--json", action="store_true")
    bp_s = bp_sub.add_parser("show", help="mostra um preset")
    bp_s.add_argument("id")
    bp_s.add_argument("--json", action="store_true")

    sub.add_parser("template", help="emite o modelo REFERENCE/BRIEF/[COLD OPEN]…[CLOSE]")

    pv = sub.add_parser("validate", help="valida um roteiro drama")
    pv.add_argument("arquivo", help="arquivo de roteiro ou - para stdin")
    pv.add_argument("--formato", default="movie-ad", dest="formato",
                    choices=[f["id"] for f in formats_list()])
    pv.add_argument("--json", action="store_true")

    ch = sub.add_parser("checklist", help="checklist antes de enviar ou lançar")
    ch.add_argument("qual", choices=["submit", "launch"])
    ch.add_argument("--json", action="store_true")

    nt = sub.add_parser("notes", help="valida notas de revisão por segundo")
    nt_sub = nt.add_subparsers(dest="acao", required=True)
    nt_v = nt_sub.add_parser("validate", help="uma linha = um segundo + um problema")
    nt_v.add_argument("arquivo", help="arquivo de notas ou -")
    nt_v.add_argument("--json", action="store_true")

    pl = sub.add_parser("plan", help="plano de variantes e testes a partir de um roteiro")
    pl.add_argument("arquivo", help="roteiro base ou -")
    pl.add_argument("--wound", default=None, help="ferida alternativa para o teste de ângulo")
    pl.add_argument("--json", action="store_true")

    pb = sub.add_parser("playbook", help="regra de orçamento e quatro testes de iteração")
    pb.add_argument("--json", action="store_true")

    ft = sub.add_parser("from-teardown", help="roteiro e plano a partir de teardown.json salvo")
    ft.add_argument("relatorio", help="teardown.json")
    ft.add_argument("--formato", default="movie-ad", dest="formato")
    ft.add_argument("--blueprint", default=None, dest="blueprint_id")
    ft.add_argument("--json", action="store_true")

    a = ap.parse_args(args)

    def _print_json(obj):
        print(json.dumps(obj, indent=2, ensure_ascii=False))

    if a.grupo == "anatomy":
        if a.acao == "list":
            rows = anatomy_parts()
            if a.json:
                _print_json(rows)
            else:
                for p in rows:
                    janela = f"{p.get('inicio_s')}–{p.get('fim_s')}s" if p.get("inicio_s") is not None else f"últimos {p.get('duracao_ultimos_s')}s"
                    print(f"{p['id']:14s} {janela:12s} [{p['secao_script']}]")
            return 0
        p = part(a.id)
        if a.json:
            _print_json(p)
        else:
            print(f"{p['nome']}\n[{p['secao_script']}]\nobjetivo: {p['objetivo']}\no que mata: {p['o_que_mata']}")
        return 0

    if a.grupo == "formats":
        if a.acao == "list":
            rows = formats_list()
            if a.json:
                _print_json(rows)
            else:
                for f in rows:
                    d = f["duracao_s"]
                    print(f"{f['id']:22s} {d['min']}–{d['max']}s  {f['nome']}")
            return 0
        f = format_by_id(a.id)
        if a.json:
            _print_json(f)
        else:
            print(f"{f['nome']}\n{f['descricao']}\nobrigatórias: {', '.join(f['partes_obrigatorias'])}\n{f['notas_producao']}")
        return 0

    if a.grupo == "blueprints":
        if a.acao == "list":
            rows = blueprints_list()
            if a.json:
                _print_json(rows)
            else:
                for b in rows:
                    print(f"{b['id']:12s} {b['nome']}")
            return 0
        b = blueprint(a.id)
        if a.json:
            _print_json(b)
        else:
            print(f"{b['nome']}\ncold open: {b['cold_open']}\nwound: {b['wound']}\npayoff: {b['payoff']}\n{b['notas']}")
        return 0

    if a.grupo == "template":
        print(script_template())
        return 0

    if a.grupo == "validate":
        r = validate_script(_ler_arquivo_ou_stdin(a.arquivo), formato=a.formato)
        if a.json:
            _print_json(r)
        elif r["ok"]:
            print(f"ok ({a.formato}): {len(r['secoes_encontradas'])} seções")
            for av in r["avisos"]:
                print(f"aviso: {av}", file=sys.stderr)
        else:
            for e in r["erros"]:
                print(f"drama: {e}", file=sys.stderr)
        return 0 if r["ok"] else 1

    if a.grupo == "checklist":
        items = checklist(a.qual)
        if a.json:
            _print_json(items)
        else:
            titulo = "Antes de enviar" if a.qual == "submit" else "Antes de lançar"
            print(titulo)
            for i, item in enumerate(items, 1):
                print(f"  {i}. {item}")
        return 0

    if a.grupo == "notes":
        r = validate_revision_notes(_ler_arquivo_ou_stdin(a.arquivo))
        if a.json:
            _print_json(r)
        elif r["ok"]:
            print(f"ok: {len(r['notas'])} notas")
        else:
            for e in r["erros"]:
                print(f"drama: {e}", file=sys.stderr)
        return 0 if r["ok"] else 1

    if a.grupo == "plan":
        r = plan_variants(_ler_arquivo_ou_stdin(a.arquivo), wound=a.wound)
        if a.json:
            _print_json(r)
        else:
            print(f"variantes: {len(r['variantes'])}, testes: {len(r['testes_playbook'])}")
        return 0

    if a.grupo == "playbook":
        doc = playbook_doc()
        if a.json:
            _print_json(doc)
        else:
            o = doc["orcamento"]
            print(f"Orçamento: ${o['diario_usd']}/dia, corte em ${o['corte_em_gasto_usd']} sem {o['meta_roas']}")
            for t in doc["testes"]:
                print(f"  {t['id']}: {t['nome']} — {t['acao']}")
        return 0

    if a.grupo == "from-teardown":
        from . import teardown_bridge as br
        rel = br.load_report(a.relatorio)
        script = br.drama_script_from_teardown(rel, formato=a.formato, blueprint_id=a.blueprint_id)
        doc = br.drama_bridge_document(rel, script, formato=a.formato, blueprint_id=a.blueprint_id)
        if a.json:
            _print_json(doc)
        else:
            print(script)
        return 0

    raise DramaError(f"grupo drama desconhecido: {a.grupo}")