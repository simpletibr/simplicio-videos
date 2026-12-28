"""Lazy Engine: bundled agent skill for ad ideas/scripts plus deterministic sorteio and placar (no LLM, no network)."""
from __future__ import annotations

import argparse
import csv
import io
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import paths

SCHEMA_SORTEIO = "simplicio.lazy-engine-sorteio/v1"
SCHEMA_PLACAR = "simplicio.lazy-engine-placar/v1"
SCHEMA_STATUS = "simplicio.lazy-engine-status/v1"

PONTES = (
    ("forma", "Que objeto comum tem esse desenho?"),
    ("sensação", "Onde mais eu sinto isso?"),
    ("expressão", "O que se fala nos 2 mundos?"),
    ("cena", "Onde essa cena já é conhecida?"),
)

VERDADES_COLS = ("id", "verdade", "origem", "ponte", "gasto", "vendas", "notas", "atualizado_em")


class LazyEngineError(Exception):
    pass


def bundled_skill_dir() -> Path:
    return paths.data_dir() / "skills" / "lazy-engine"


def resolve_skill_dir(explicit: Path | None) -> Path:
    d = explicit or bundled_skill_dir()
    if not d.is_dir():
        raise LazyEngineError(f"pasta da skill não encontrada: {d}")
    if not (d / "SKILL.md").is_file():
        raise LazyEngineError(f"SKILL.md ausente em {d}")
    return d


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise LazyEngineError(f"arquivo não encontrado: {path}")
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return []
    return list(csv.DictReader(io.StringIO("\n".join(lines))))


def _read_mundos(path: Path) -> list[str]:
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return []
    # mundos.csv is a single column; the header line is the literal "mundo"
    if lines[0].lower() == "mundo":
        return lines[1:]
    return lines


def sorteio(*, skill_dir: Path, seed: int | None = None) -> dict:
    base = skill_dir / "base"
    fatos = _read_csv_rows(base / "fatos.csv")
    headlines = _read_csv_rows(base / "headlines.csv")
    mundos = _read_mundos(base / "mundos.csv")
    if not fatos:
        raise LazyEngineError("base/fatos.csv vazio")
    if not headlines:
        raise LazyEngineError("base/headlines.csv vazio")
    if not mundos:
        raise LazyEngineError("base/mundos.csv vazio")

    rng = random.Random(seed)
    ponte_id, pergunta = rng.choice(PONTES)
    out = {
        "schema": SCHEMA_SORTEIO,
        "seed": seed,
        "fato": rng.choice(fatos),
        "headline": rng.choice(headlines),
        "mundo": rng.choice(mundos),
        "ponte": ponte_id,
        "pergunta_ponte": pergunta,
    }
    return out


def _parse_float(val: str) -> float | None:
    s = (val or "").strip().replace(",", ".")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _cpa(gasto: float | None, vendas: float | None) -> float | None:
    if gasto is None or vendas is None or vendas <= 0:
        return None
    return gasto / vendas


def _eficiencia(gasto: float | None, vendas: float | None) -> float | None:
    if gasto is None or vendas is None or gasto <= 0:
        return None
    return vendas / gasto


def _load_verdades(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return []
        missing = [c for c in VERDADES_COLS if c not in reader.fieldnames]
        if missing:
            raise LazyEngineError(f"base/verdades.csv: colunas faltando: {', '.join(missing)}")
        return [{k: (row.get(k) or "").strip() for k in VERDADES_COLS} for row in reader]


def _write_verdades(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=VERDADES_COLS, lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in VERDADES_COLS})


def placar_rank(*, skill_dir: Path) -> dict:
    path = skill_dir / "base" / "verdades.csv"
    rows = _load_verdades(path)
    ranked: list[dict] = []
    for row in rows:
        gasto = _parse_float(row.get("gasto", ""))
        vendas = _parse_float(row.get("vendas", ""))
        cpa = _cpa(gasto, vendas)
        eff = _eficiencia(gasto, vendas)
        ranked.append({**row, "cpa": cpa, "eficiencia": eff})

    def sort_key(item: dict) -> tuple:
        eff = item.get("eficiencia")
        vendas = _parse_float(item.get("vendas", "")) or 0.0
        cpa = item.get("cpa")
        eff_key = eff if eff is not None else -1.0
        cpa_key = cpa if cpa is not None else float("inf")
        return (-eff_key, -vendas, cpa_key)

    ranked.sort(key=sort_key)
    for i, item in enumerate(ranked, 1):
        item["rank"] = i
    return {"schema": SCHEMA_PLACAR, "arquivo": str(path), "total": len(ranked), "ranking": ranked}


def placar_update(
    *,
    skill_dir: Path,
    row_id: str,
    gasto: str | None = None,
    vendas: str | None = None,
    notas: str | None = None,
) -> dict:
    path = skill_dir / "base" / "verdades.csv"
    rows = _load_verdades(path)
    found = False
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for row in rows:
        if row.get("id") != row_id:
            continue
        found = True
        if gasto is not None:
            row["gasto"] = gasto
        if vendas is not None:
            row["vendas"] = vendas
        if notas is not None:
            row["notas"] = notas
        row["atualizado_em"] = now
        break
    if not found:
        raise LazyEngineError(f"id não encontrado em verdades.csv: {row_id}")
    _write_verdades(path, rows)
    return {"schema": SCHEMA_PLACAR, "ok": True, "id": row_id, "arquivo": str(path)}


def placar_add(
    *,
    skill_dir: Path,
    row_id: str,
    verdade: str,
    origem: str = "",
    ponte: str = "",
    gasto: str = "",
    vendas: str = "",
    notas: str = "",
) -> dict:
    if not row_id.strip():
        raise LazyEngineError("id obrigatório")
    if not verdade.strip():
        raise LazyEngineError("verdade obrigatória")
    path = skill_dir / "base" / "verdades.csv"
    rows = _load_verdades(path)
    if any(r.get("id") == row_id for r in rows):
        raise LazyEngineError(f"id já existe: {row_id}")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    rows.append(
        {
            "id": row_id,
            "verdade": verdade,
            "origem": origem,
            "ponte": ponte,
            "gasto": gasto,
            "vendas": vendas,
            "notas": notas,
            "atualizado_em": now,
        }
    )
    _write_verdades(path, rows)
    return {"schema": SCHEMA_PLACAR, "ok": True, "id": row_id, "arquivo": str(path)}


def status_doc(*, skill_dir: Path | None = None) -> dict:
    d = resolve_skill_dir(skill_dir)
    skill_md = d / "SKILL.md"
    return {
        "schema": SCHEMA_STATUS,
        "skill_dir": str(d),
        "skill_md": str(skill_md),
        "bundled": d.resolve() == bundled_skill_dir().resolve(),
    }


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def run_lazy_engine(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="simplicio-video lazy-engine")
    ap.add_argument("--dir", type=Path, default=None, help="pasta da skill (padrão: cópia empacotada)")
    sub = ap.add_subparsers(dest="grupo", required=True)

    wh = sub.add_parser("where", help="caminho da skill empacotada ou --dir")
    wh.add_argument("--json", action="store_true")

    so = sub.add_parser("sorteio", help="sorteia fato, headline, mundo e ponte (com --seed reprodutível)")
    so.add_argument("--seed", type=int, default=None)
    so.add_argument("--json", action="store_true")

    pl = sub.add_parser("placar", help="placar de verdades testadas (gasto, vendas, CPA, eficiência)")
    pl_sub = pl.add_subparsers(dest="acao", required=True)
    pl_r = pl_sub.add_parser("rank", help="rankeia anúncios com métricas")
    pl_r.add_argument("--json", action="store_true")
    pl_u = pl_sub.add_parser("update", help="atualiza gasto/vendas de um id")
    pl_u.add_argument("id")
    pl_u.add_argument("--gasto")
    pl_u.add_argument("--vendas")
    pl_u.add_argument("--notas")
    pl_u.add_argument("--json", action="store_true")
    pl_a = pl_sub.add_parser("add", help="adiciona linha em verdades.csv")
    pl_a.add_argument("id")
    pl_a.add_argument("verdade")
    pl_a.add_argument("--origem", default="")
    pl_a.add_argument("--ponte", default="")
    pl_a.add_argument("--gasto", default="")
    pl_a.add_argument("--vendas", default="")
    pl_a.add_argument("--notas", default="")
    pl_a.add_argument("--json", action="store_true")

    a = ap.parse_args(argv)

    skill_dir = resolve_skill_dir(a.dir)

    if a.grupo == "where":
        doc = status_doc(skill_dir=skill_dir)
        if a.json:
            _print_json(doc)
        else:
            print(doc["skill_dir"])
        return 0

    if a.grupo == "sorteio":
        doc = sorteio(skill_dir=skill_dir, seed=a.seed)
        if a.json:
            _print_json(doc)
        else:
            f = doc["fato"]
            h = doc["headline"]
            print(f"seed: {doc['seed']}")
            print(f"mundo: {doc['mundo']}")
            print(f"ponte: {doc['ponte']} — {doc['pergunta_ponte']}")
            print(f"fato [{f.get('id', '?')}]: {f.get('fato', '')}")
            print(f"headline [{h.get('id', '?')}]: {h.get('headline', '')}")
        return 0

    if a.grupo == "placar":
        if a.acao == "rank":
            doc = placar_rank(skill_dir=skill_dir)
            if a.json:
                _print_json(doc)
            elif not doc["ranking"]:
                print("placar vazio: nenhuma linha em base/verdades.csv além do cabeçalho")
            else:
                for row in doc["ranking"]:
                    eff = row.get("eficiencia")
                    cpa = row.get("cpa")
                    eff_s = f"{eff:.4f}" if eff is not None else "—"
                    cpa_s = f"{cpa:.2f}" if cpa is not None else "—"
                    print(
                        f"{row['rank']:3d}  {row['id']:12s}  eff={eff_s}  cpa={cpa_s}  "
                        f"gasto={row.get('gasto') or '—'}  vendas={row.get('vendas') or '—'}  "
                        f"{row.get('verdade', '')[:60]}"
                    )
            return 0
        if a.acao == "update":
            doc = placar_update(
                skill_dir=skill_dir,
                row_id=a.id,
                gasto=a.gasto,
                vendas=a.vendas,
                notas=a.notas,
            )
            if a.json:
                _print_json(doc)
            else:
                print(f"atualizado: {a.id}")
            return 0
        if a.acao == "add":
            doc = placar_add(
                skill_dir=skill_dir,
                row_id=a.id,
                verdade=a.verdade,
                origem=a.origem,
                ponte=a.ponte,
                gasto=a.gasto,
                vendas=a.vendas,
                notas=a.notas,
            )
            if a.json:
                _print_json(doc)
            else:
                print(f"adicionado: {a.id}")
            return 0

    raise LazyEngineError(f"subcomando desconhecido: {a.grupo}")


def main_sorteio_cli(skill_dir: Path, argv: list[str] | None = None) -> int:
    """Entry for skill-local scripts/sorteio.py."""
    ap = argparse.ArgumentParser(description="Lazy Engine sorteio (determinístico com --seed)")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    doc = sorteio(skill_dir=skill_dir, seed=args.seed)
    if args.json:
        _print_json(doc)
    else:
        f, h = doc["fato"], doc["headline"]
        print(f"seed: {doc['seed']}\nmundo: {doc['mundo']}\nponte: {doc['ponte']}")
        print(f"fato: {f.get('fato', '')}\nheadline: {h.get('headline', '')}")
    return 0


def main_placar_cli(skill_dir: Path, argv: list[str] | None = None) -> int:
    """Entry for skill-local scripts/placar.py."""
    argv = list(argv or sys.argv[1:])
    return run_lazy_engine(["--dir", str(skill_dir), "placar", *argv])


if __name__ == "__main__":
    raise SystemExit(run_lazy_engine())