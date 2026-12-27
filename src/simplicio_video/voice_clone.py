"""Voice cloning / local-engine providers: voxcpm, openvoice, voicestudio.

Each writes one raw WAV take to `dst`; voice.py then runs the same trim/chain/48 kHz processing as every provider and
never time-stretches. Engines stay out of this package: VoxCPM and OpenVoice run through their own CLI/env, and
VoiceStudio (AGPL-3.0) is only reached over its local OpenAI-compatible HTTP API, never vendored or imported.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import childio, hostos, paths, voicestudio as voicestudiomod  # `voicestudio` below is the provider function, not the module


class CloneVoiceError(SystemExit):
    pass


def voxcpm(S: dict, text: str, dst: Path, ref: Path | None) -> None:
    """VoxCPM2 (Apache-2.0): voice design from `control`, or cloning from a reference clip (+ transcript = ultimate cloning)."""
    exe = os.environ.get("VOXCPM_BIN") or shutil.which("voxcpm")
    if not exe:
        raise CloneVoiceError("provider=voxcpm: `voxcpm` CLI not found. pip install voxcpm (Python 3.10-3.12, PyTorch >= 2.5) or set VOXCPM_BIN.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if ref:
        cmd = [exe, "clone", "--text", text, "--reference-audio", str(ref), "--output", str(dst)]
        if S.get("reference_text"):
            cmd += ["--prompt-audio", str(ref), "--prompt-text", S["reference_text"]]
        if S.get("control"):
            cmd += ["--control", S["control"]]
    else:
        cmd = [exe, "design", "--text", text, "--output", str(dst)]
        if S.get("control"):
            cmd += ["--control", S["control"]]
    # no `--seed`: the installed VoxCPM2 CLI (voxcpm, 2026-10) rejects it, so every clone failed. `seed` stays in the contract
    # and in the cache key only; the take is not bit-reproducible, as voices/voxcpm.md says.
    if os.environ.get("VOXCPM_DEVICE"):  # e.g. mps on Apple silicon; `auto` picked cpu there, ~20x slower
        cmd += ["--device", os.environ["VOXCPM_DEVICE"]]
    childio.check_child(cmd)


def openvoice(S: dict, text: str, dst: Path, ref: Path | None, base_take) -> None:
    """OpenVoice V2 (MIT): Kokoro base take -> tone-color conversion to the reference speaker. `base_take(text, path)` makes the base."""
    if ref is None:
        raise CloneVoiceError("provider=openvoice: set voz.providers.openvoice.reference_audio (a clean 10-30 s clip of an authorized speaker)")
    py = os.environ.get("OPENVOICE_PY")
    ckpt = os.environ.get("OPENVOICE_CHECKPOINTS") or str(hostos.home_dir() / ".local/share/simplicio-tts/openvoice/checkpoints_v2")
    if not py or not Path(py).exists():
        raise CloneVoiceError(f"provider=openvoice: set OPENVOICE_PY to a Python with OpenVoice installed (see {paths.doc_url('voices/openvoice.md')})")
    if not (Path(ckpt) / "converter" / "checkpoint.pth").is_file():
        raise CloneVoiceError(f"provider=openvoice: checkpoints_v2 not found at {ckpt} (set OPENVOICE_CHECKPOINTS)")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        base = Path(td) / "base.wav"
        base_take(text, base)
        childio.check_child([py, str(paths.ENGINE_DIR / "openvoice_convert.py"), ckpt, str(base), str(ref), str(dst)])


_BLANK_OR_CONTROL = re.compile(r"[\x00-\x20\x7f]")  # what http.client refuses in a URL (a traceback, not an error): blanks and control characters


def _usable_base(base: str) -> bool:
    """A base urllib can use: http or https, a host, a numeric port if any, ASCII and no blank or control character."""
    if not base.isascii() or _BLANK_OR_CONTROL.search(base):
        return False
    try:
        parts = urllib.parse.urlsplit(base)
        parts.port  # raises ValueError for a port that is not 0-65535 (or not a number); urlsplit itself for an IPv6 literal that does not close
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.hostname)


def voicestudio_url() -> str:
    """The base of the local app, read in ONE place: voicestudio.base_url() (VOICESTUDIO_URL, OMNIVOICE_URL, the ports, else
    http://127.0.0.1:3900). Its errors are this module's, like every other one here: a SystemExit with the provider's prefix."""
    try:
        base = voicestudiomod.base_url()
    except voicestudiomod.VoiceStudioError as e:
        raise CloneVoiceError(f"provider=voicestudio: {e}") from None
    if not _usable_base(base):
        # only an explicit URL can fail (a base built from a port is http://127.0.0.1:<digits>): the first of the two variables that is set decided it.
        # The value is not echoed: a URL can carry a password.
        var = "VOICESTUDIO_URL" if os.environ.get("VOICESTUDIO_URL") else "OMNIVOICE_URL"
        raise CloneVoiceError(f"provider=voicestudio: {var} must be an http:// or https:// URL with a host, such as http://127.0.0.1:3900 "
                              "(ASCII, no spaces, numeric port)")
    return base


def voicestudio(S: dict, text: str, dst: Path) -> None:
    """VoiceStudio local API (OpenAI-compatible POST /v1/audio/speech). `voice` = a voice-profile id (your clone)."""
    body = {"model": S["model"], "voice": S["voice"], "input": text, "response_format": "wav"}
    headers = {"Content-Type": "application/json"}
    if os.environ.get("VOICESTUDIO_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["VOICESTUDIO_API_KEY"]
    req = urllib.request.Request(voicestudio_url() + "/v1/audio/speech", data=json.dumps(body).encode(), headers=headers, method="POST")
    try:
        with _urlopen(req, timeout=300) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        raise CloneVoiceError(f"provider=voicestudio: HTTP {e.code}: {e.read().decode('utf8', 'replace')[:500]}") from None
    except urllib.error.URLError as e:
        raise CloneVoiceError(f"provider=voicestudio: backend not reachable at {voicestudio_url()} ({e.reason}). Start VoiceStudio or set VOICESTUDIO_URL.") from None
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)


def audio8(S: dict, text: str, dst: Path, ref: Path | None) -> None:
    """Audio8 TTS (Apache-2.0): zero-shot cloning from `ref` (+ its transcript). Runs the `audio8-tts` CLI from its own env."""
    exe = os.environ.get("AUDIO8_TTS_BIN") or shutil.which("audio8-tts")
    if not exe:
        raise CloneVoiceError("provider=audio8: `audio8-tts` CLI not found. Install the audio8_tts repo in its own venv and set AUDIO8_TTS_BIN.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [exe, "--model", S["model"], "--text", text, "--output", str(dst)]
    if ref:
        cmd += ["--reference-audio", str(ref)]
        if S.get("reference_text"):
            cmd += ["--reference-text", S["reference_text"]]
    if S.get("device"):
        cmd += ["--device", S["device"]]
    childio.check_child(cmd)


def _urlopen(req, timeout):
    """`urlopen`, but a redirect to another host does not take the VoiceStudio key along: `rede.urlopen_seguro`, looked up at the call (a test that
    replaces it replaces it here too). It sits at the end of the file, with its import, so that every line above stays where docs/reference cites it."""
    from . import rede
    return rede.urlopen_seguro(req, timeout=timeout)
