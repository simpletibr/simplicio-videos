"""Deterministic multi-step recipes (documentation machines): chain CLI steps without running them.

The engine does not post, does not call paid APIs and does not run ffmpeg here: it only emits the ordered steps.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCHEMA_SHORTS_SOCIAL = "simplicio.video-recipe-shorts-social/v1"
SCHEMA_DUB = "simplicio.video-recipe-dub/v1"


class RecipeError(Exception):
    pass


HELP_DESC = (
    "Receitas determinísticas que encadeiam subcomandos do motor: só documenta os passos em ordem "
    "(não executa ffmpeg, não posta, não gasta crédito). Use com `--json` para integrar um agente."
)
HELP_EPILOG = (
    "exemplos:\n"
    "  simplicio-video recipe shorts-social FONTEM.mp4 -o work/ --caption \"Gancho #tag\" --target tiktok=@conta --json\n"
    "  simplicio-video recipe creator-idioma video.mp4 -o work/dub --idioma en --box 100,200,400,80"
)


def recipe_shorts_social(*, fonte: str, out_dir: str, transcript: str, clips: int = 5,
                         min_s: float = 20, max_s: float = 60, caption: str, targets: list[str],
                         schedule_at: str | None = None, timezone: str | None = None) -> dict:
    """Cortes 9:16 + legendas + social.plan — passos para o agente, deterministic."""
    base = Path(out_dir)
    plano = base / "plano.json"
    cortes = base / "cortes"
    steps = [
        {"n": 1, "cmd": "simplicio-video shorts inspect", "args": [fonte]},
        {"n": 2, "cmd": "simplicio-video edit transcribe", "args": [fonte, "-o", transcript, "--lang", "pt"]},
        {"n": 3, "cmd": "simplicio-video shorts plan", "args": [fonte, "--transcript", transcript,
               "--clips", str(clips), "--min", str(min_s), "--max", str(max_s), "-o", str(plano)]},
        {"n": 4, "cmd": "(revisar)", "args": [str(plano), "ajuste janelas que cortam frase no meio"]},
        {"n": 5, "cmd": "simplicio-video shorts cut", "args": [fonte, str(plano), "--subs", "-o", str(cortes)]},
        {"n": 6, "cmd": "por corte em manifest.json", "args": [
            "simplicio-video media burn CORTE.mp4 CORTE.ass -o CORTE-legenda.mp4",
            "simplicio-video qc run CORTE-legenda.mp4 --json",
        ]},
        {"n": 7, "cmd": "simplicio-video social plan", "args": [
            str(cortes / "c01.mp4"), "--caption", caption, "--target", *targets,
            *(["--at", schedule_at, "--timezone", timezone] if schedule_at and timezone else []),
        ]},
        {"n": 8, "cmd": "simplicio-video social check", "args": [str(cortes / "social.plan.json")]},
        {"n": 9, "cmd": "simplicio-video social recipe", "args": [str(cortes / "social.plan.json"), "--json"],
         "nota": "O motor não posta: o agente publica com o MCP do provedor após o sim do usuário."},
    ]
    return {
        "schema": SCHEMA_SHORTS_SOCIAL,
        "fonte": fonte,
        "out_dir": str(base),
        "transcript": transcript,
        "regra": "Nada publica automaticamente; revise o plano antes de qualquer postagem.",
        "steps": steps,
    }


def recipe_creator_idioma(*, fonte: str, out_dir: str, idioma_destino: str = "en",
                          box: str = "0,0,0,0") -> dict:
    """Mask + voicestudio + voice-track + replace-audio — receita documentada (creator em outro idioma)."""
    base = Path(out_dir)
    steps = [
        {"n": 1, "cmd": "simplicio-video media probe", "args": [fonte]},
        {"n": 2, "cmd": "simplicio-video media sheet", "args": [fonte, "-o", str(base / "sheet.jpg")]},
        {"n": 3, "cmd": "simplicio-video edit transcribe", "args": [fonte, "-o", str(base / "words.json")]},
        {"n": 4, "cmd": "(você)", "args": ["Escreva cues.json com start/end/text traduzido para " + idioma_destino]},
        {"n": 5, "cmd": "simplicio-video media mask", "args": [fonte, "--box", box, "-o", str(base / "sem-texto.mp4")]},
        {"n": 6, "cmd": "simplicio-video voicestudio clone", "args": ["REFERENCIA.wav", "--name", "Cliente", "--language", idioma_destino]},
        {"n": 7, "cmd": "por cue", "args": ["simplicio-video voicestudio tts --text ... -o cue-NN.wav"]},
        {"n": 8, "cmd": "simplicio-video media voice-track", "args": [str(base / "cues.json"), "-o", str(base / "voz.wav"), "--duration", "DUR"]},
        {"n": 9, "cmd": "simplicio-video media replace-audio", "args": [str(base / "sem-texto.mp4"), str(base / "voz.wav"),
               "-o", str(base / "dublado.mp4")]},
        {"n": 10, "cmd": "simplicio-video qc run", "args": [str(base / "dublado.mp4"), "--json"]},
    ]
    return {"schema": SCHEMA_DUB, "fonte": fonte, "out_dir": str(base), "idioma_destino": idioma_destino, "steps": steps}


def run_recipe(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="simplicio-video recipe", description="Receitas determinísticas (só documenta passos; não executa).")
    sub = ap.add_subparsers(dest="nome", required=True)
    ss = sub.add_parser("shorts-social", help="shorts + legendas + social.plan")
    ss.add_argument("fonte", help="vídeo longo")
    ss.add_argument("-o", "--out-dir", required=True, help="pasta de trabalho")
    ss.add_argument("--transcript", default=None, help="words.json (padrão: <out-dir>/words.json)")
    ss.add_argument("--clips", type=int, default=5)
    ss.add_argument("--min", type=float, default=20, dest="min_s")
    ss.add_argument("--max", type=float, default=60, dest="max_s")
    ss.add_argument("--caption", required=True, help="legenda base para social plan")
    ss.add_argument("--target", action="append", default=[], required=True)
    ss.add_argument("--at", dest="schedule_at")
    ss.add_argument("--timezone")
    ss.add_argument("--json", action="store_true")
    db = sub.add_parser("creator-idioma", help="mask + voicestudio + voice-track (dublagem)")
    db.add_argument("fonte")
    db.add_argument("-o", "--out-dir", required=True)
    db.add_argument("--idioma", default="en", dest="idioma_destino")
    db.add_argument("--box", default="0,0,0,0", help="caixa delogo x,y,w,h")
    db.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.nome == "shorts-social":
            tr = str(a.transcript or Path(a.out_dir) / "words.json")
            doc = recipe_shorts_social(fonte=a.fonte, out_dir=a.out_dir, transcript=tr, clips=a.clips, min_s=a.min_s,
                                       max_s=a.max_s, caption=a.caption, targets=a.target,
                                       schedule_at=a.schedule_at, timezone=a.timezone)
        else:
            doc = recipe_creator_idioma(fonte=a.fonte, out_dir=a.out_dir, idioma_destino=a.idioma_destino, box=a.box)
    except RecipeError as e:
        print(f"recipe: {e}", file=sys.stderr)
        return 1
    if a.json:
        print(json.dumps(doc, indent=2, ensure_ascii=False))
    else:
        for s in doc["steps"]:
            print(f"{s['n']}. {s['cmd']} " + " ".join(str(x) for x in s.get("args", [])))
    return 0