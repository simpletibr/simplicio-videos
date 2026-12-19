"""`simplicio-video qc`: controle de qualidade de um MP4 (ffmpeg e ffprobe; sem modelo, sem rede).

`qc congelado` acha os intervalos em que o vídeo fica num mesmo quadro por pelo menos --min-s segundos (filtro freezedetect
do ffmpeg, ruído 0.001). Um quadro congelado até o fim do arquivo é fechado com a duração do arquivo.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

from . import mediaio

SCHEMA = "simplicio.qc-congelado/v1"
RUIDO = 0.001
# The examples at the foot of the help of `qc` and of `qc congelado` (the CLI's page of `qc` uses this text too).
EXEMPLOS = ("exemplos:\n  simplicio-video qc congelado out/video.mp4\n"
            "  simplicio-video qc congelado out/video.mp4 --min-s 0.3 --json")


class QcError(Exception):
    pass


def adiciona_acoes(ap: argparse.ArgumentParser) -> None:
    """Acrescenta as ações do qc a um parser (o da CLI e o próprio run_qc usam o mesmo)."""
    acoes = ap.add_subparsers(dest="acao", metavar="AÇÃO", title="ações", required=True)
    c = acoes.add_parser("congelado", help="intervalos de quadro congelado (ffmpeg freezedetect)",
                         description="Lista os trechos em que o vídeo fica num mesmo quadro por pelo menos --min-s segundos. "
                                     "Um quadro congelado até o fim do arquivo é fechado com a duração do arquivo.",
                         epilog=EXEMPLOS)
    c.add_argument("mp4", help="MP4 a conferir")
    c.add_argument("--min-s", type=float, default=0.5, metavar="S",
                   help="duração mínima do quadro congelado, em segundos (padrão 0.5)")
    c.add_argument("--json", action="store_true", help=f"saída JSON ({SCHEMA}): intervalos com inicio_s, fim_s e duracao_s")
    f = acoes.add_parser("final", help="QA final: preço na tela (OCR), rosto, black/freeze/silêncio, resolução, loudness",
                         description="Gate de saída de um MP4 pronto: resolução/fps/bitrate, blackdetect, freezedetect, silencedetect, loudness (loudnorm measure), OCR de preço (tesseract, se houver) e presença de rosto (OpenCV, se houver). Ferramenta ausente vira warn, nunca pass silencioso. Saída 1 se algum check falhar.")
    f.add_argument("mp4", help="MP4 a conferir")
    f.add_argument("--width", type=int, default=1080); f.add_argument("--height", type=int, default=1920)
    f.add_argument("--json", action="store_true", help="saída JSON (simplicio.qc-final/v1)")


def _parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="simplicio-video qc", description="Controle de qualidade de um MP4 com ffmpeg e ffprobe, "
                                 "sem modelo e sem rede.")
    adiciona_acoes(ap)
    return ap


def _duracao_arquivo(mp4: Path) -> float:
    p = mediaio.run_ffprobe(mediaio.DURATION_ARGS, mp4, ffprobe=mediaio.PATH_FFPROBE, check=False)
    if p.returncode != 0 or not p.stdout.strip():
        raise QcError(f"qc: ffprobe não leu a duração de {mp4}")
    return float(p.stdout.strip())


def detecta_congelado(mp4: Path, min_s: float) -> list[dict]:
    if min_s <= 0:
        raise QcError("qc: --min-s tem de ser maior que zero")
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-map", "0:v:0",
           "-vf", f"freezedetect=n={RUIDO}:d={min_s:g}", "-f", "null", "-"]
    p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if p.returncode != 0:
        raise QcError(f"qc: ffmpeg falhou ao ler {mp4}:\n{(p.stderr or '')[-1500:]}")
    inicios = [float(x) for x in re.findall(r"freeze_start: ([0-9.]+)", p.stderr)]
    duracoes = [float(x) for x in re.findall(r"freeze_duration: ([0-9.]+)", p.stderr)]
    intervalos = []
    for i, inicio in enumerate(inicios):
        if i < len(duracoes):
            dur = duracoes[i]
        else:  # quadro congelado até o fim do arquivo: o freezedetect não escreve a duração
            dur = _duracao_arquivo(mp4) - inicio
        dur = round(max(dur, 0.0), 3)
        intervalos.append({"inicio_s": round(inicio, 3), "fim_s": round(inicio + dur, 3), "duracao_s": dur})
    return intervalos


def run_qc(args: list[str]) -> int:
    """Roda `simplicio-video qc ...` e devolve o código de saída (0 ok; 2 uso; erros de dado levantam QcError)."""
    try:
        ns = _parser().parse_args(args)
    except SystemExit as e:  # argparse já imprimiu a ajuda ou o erro de uso
        return int(e.code or 0)
    mp4 = Path(ns.mp4).expanduser()
    if not mp4.is_file():
        raise QcError(f"qc: arquivo não encontrado: {mp4}")
    if ns.acao == "final":
        doc = qa_final(mp4, ns.width, ns.height)
        if ns.json:
            print(json.dumps(doc, ensure_ascii=False, indent=2))
        else:
            for nome, chk in doc["checks"].items():
                print(f"{chk['status']:4s} {nome}: {chk['detail']}")
            print("QA final:", "OK" if doc["ok"] else "FALHOU")
        return 0 if doc["ok"] else 1
    intervalos = detecta_congelado(mp4, ns.min_s)
    if ns.json:
        doc = {"schema": SCHEMA, "arquivo": str(mp4), "min_s": ns.min_s, "intervalos": intervalos}
        print(json.dumps(doc, ensure_ascii=False, indent=2))
        return 0
    print(f"{len(intervalos)} intervalo(s) de quadro congelado com pelo menos {ns.min_s:g} s em {mp4.name}")
    for iv in intervalos:
        print(f"  de {iv['inicio_s']:.3f} s a {iv['fim_s']:.3f} s ({iv['duracao_s']:.3f} s)")
    return 0


# ---- QA final (gate de saída) ----
import shutil as _shutil, tempfile as _tempfile
PRECO_RE = re.compile(r"(R\$\s*\d|\b\d+[.,]\d{2}\s*(reais|brl)\b|\bpre[çc]o\b)", re.I)

def _ff(args, mp4):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), *args], stdin=subprocess.DEVNULL, capture_output=True, text=True)

def qa_final(mp4: Path, width: int = 1080, height: int = 1920) -> dict:
    from .finalize import _probe
    info = _probe(mp4); checks = {}
    def chk(nome, status, detail): checks[nome] = {"status": status, "detail": detail}
    chk("resolucao", "pass" if (info["width"], info["height"]) == (width, height) else "fail",
        f"{info['width']}x{info['height']} (esperado {width}x{height}), {info['duration_s']:.1f}s, {info['bit_rate']//1000} kbps")
    r = _ff(["-vf", "blackdetect=d=0.5:pix_th=0.10", "-an", "-f", "null", "-"], mp4)
    blacks = re.findall(r"black_start:([0-9.]+)", r.stderr)
    chk("black", "fail" if blacks else "pass", f"{len(blacks)} trecho(s) preto(s) >=0.5s")
    frozen = detecta_congelado(mp4, 1.0)
    chk("freeze", "fail" if frozen else "pass", f"{len(frozen)} congelamento(s) >=1s")
    if info["has_audio"]:
        r = _ff(["-af", "silencedetect=noise=-45dB:d=2", "-vn", "-f", "null", "-"], mp4)
        sils = re.findall(r"silence_start: ([0-9.]+)", r.stderr)
        chk("silencio", "warn" if sils else "pass", f"{len(sils)} silêncio(s) >=2s")
        r = _ff(["-af", "loudnorm=print_format=json", "-vn", "-f", "null", "-"], mp4)
        m = re.search(r"\{[^}]*input_i[^}]*\}", r.stderr, re.S)
        lufs = float(json.loads(m.group(0))["input_i"]) if m else None
        chk("loudness", "pass" if lufs is not None and -17 <= lufs <= -11 else "warn", f"{lufs} LUFS (alvo -14)")
    else:
        chk("silencio", "fail", "sem trilha de áudio"); chk("loudness", "fail", "sem trilha de áudio")
    # OCR de preço + rosto sobre quadros amostrados (1 a cada ~5s, máx 8)
    with _tempfile.TemporaryDirectory() as td:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", "fps=1/5,scale=540:-2", f"{td}/f%03d.png"],
                       stdin=subprocess.DEVNULL, capture_output=True)
        frames = sorted(Path(td).glob("*.png"))[:8]
        if _shutil.which("tesseract") and frames:
            textos = []
            for fr in frames:
                t = subprocess.run(["tesseract", str(fr), "stdout", "-l", "por+eng"], capture_output=True, text=True)
                textos.append(t.stdout)
            achou = [t.strip()[:80] for t in textos if PRECO_RE.search(t)]
            chk("preco_ocr", "fail" if achou else "pass", f"preço na tela: {achou}" if achou else f"sem preço em {len(frames)} quadros (OCR)")
        else:
            chk("preco_ocr", "warn", "tesseract ausente: preço na tela NÃO conferido")
        try:
            import cv2  # type: ignore
            casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
            faces = 0
            for fr in frames:
                img = cv2.imread(str(fr)); gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                faces += len(casc.detectMultiScale(gray, 1.1, 5))
            chk("rosto", "pass" if faces else "warn", f"{faces} rosto(s) em {len(frames)} quadros (OpenCV haar)")
        except Exception:
            chk("rosto", "warn", "OpenCV ausente: rosto NÃO conferido")
    ok = all(c["status"] != "fail" for c in checks.values())
    return {"schema": "simplicio.qc-final/v1", "arquivo": str(mp4), "ok": ok, "info": info, "checks": checks}
