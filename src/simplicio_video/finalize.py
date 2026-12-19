"""`simplicio-video finalize`: HD 1080x1920 profile (denoise+lanczos+sharpen, CRF16, loudnorm, faststart, manifest). Never overwrites input."""
from __future__ import annotations
import argparse, hashlib, json, subprocess
from pathlib import Path
SCHEMA="simplicio.finalize/v1"
class FinalizeError(Exception): pass
def _probe(p:Path)->dict:
    r=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,width,height,avg_frame_rate:format=duration,bit_rate","-of","json",str(p)],capture_output=True,text=True)
    if r.returncode: raise FinalizeError(f"ffprobe falhou: {r.stderr[-500:]}")
    d=json.loads(r.stdout); v=next((s for s in d.get("streams",[]) if s.get("codec_type")=="video"),{})
    return {"width":v.get("width"),"height":v.get("height"),"duration_s":float(d.get("format",{}).get("duration") or 0),
            "bit_rate":int(d.get("format",{}).get("bit_rate") or 0),"has_audio":any(s.get("codec_type")=="audio" for s in d.get("streams",[]))}
def _sha(p:Path)->str:
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()
def finalize(inp:Path,out:Path|None=None,width=1080,height=1920,crf=16,loudness=-14.0,force=False)->dict:
    inp=Path(inp).expanduser()
    if not inp.is_file(): raise FinalizeError(f"arquivo não encontrado: {inp}")
    out=Path(out).expanduser() if out else inp.with_name(f"{inp.stem}-{width}x{height}{inp.suffix}")
    if out.resolve()==inp.resolve(): raise FinalizeError("saída igual à entrada: finalize nunca sobrescreve o original")
    if out.exists() and not force: raise FinalizeError(f"saída já existe (use --force): {out}")
    src=_probe(inp); out.parent.mkdir(parents=True,exist_ok=True)
    vf=(f"hqdn3d=1.2:1.2:4:4,scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop={width}:{height},cas=0.45,unsharp=5:5:0.35:5:5:0.0,format=yuv420p")
    cmd=["ffmpeg","-y","-v","error","-i",str(inp),"-vf",vf,"-c:v","libx264","-crf",str(crf),"-preset","medium"]
    if src["has_audio"]: cmd+=["-af",f"loudnorm=I={loudness}:TP=-1.5:LRA=11","-c:a","aac","-b:a","192k"]
    cmd+=["-movflags","+faststart",str(out)]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: raise FinalizeError(f"ffmpeg falhou: {r.stderr[-1200:]}")
    doc={"schema":SCHEMA,"input":str(inp),"output":str(out),"profile":{"width":width,"height":height,"crf":crf,"loudness_lufs":loudness,"filter":vf},
         "source":src,"result":_probe(out),"sha256":_sha(out)}
    man=out.with_suffix(out.suffix+".finalize.json"); man.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    doc["manifest"]=str(man); return doc
def run_finalize(args:list[str])->int:
    ap=argparse.ArgumentParser(prog="simplicio-video finalize",description="Finaliza MP4 em HD vertical 1080x1920 (denoise, lanczos, sharpen, CRF16, loudnorm -14 LUFS, faststart) e grava manifest. Nunca sobrescreve a entrada.")
    ap.add_argument("mp4"); ap.add_argument("-o","--out"); ap.add_argument("--width",type=int,default=1080); ap.add_argument("--height",type=int,default=1920)
    ap.add_argument("--crf",type=int,default=16); ap.add_argument("--loudness",type=float,default=-14.0); ap.add_argument("--force",action="store_true"); ap.add_argument("--json",action="store_true")
    try: ns=ap.parse_args(args)
    except SystemExit as e: return int(e.code or 0)
    doc=finalize(Path(ns.mp4),Path(ns.out) if ns.out else None,ns.width,ns.height,ns.crf,ns.loudness,ns.force)
    print(json.dumps(doc,ensure_ascii=False,indent=2) if ns.json else f"finalize: {doc['output']} ({doc['result']['width']}x{doc['result']['height']}) manifest={doc['manifest']}")
    return 0
