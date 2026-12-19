"""`simplicio-video stitch`: join 10s segments into one script video (xfade/acrossfade, optional SRT burn, manifest)."""
from __future__ import annotations
import argparse, json, subprocess
from pathlib import Path
from .finalize import _probe,_sha,FinalizeError
SCHEMA="simplicio.stitch/v1"
class StitchError(Exception): pass
def stitch(inputs:list[Path],out:Path,crossfade=0.3,width=1080,height=1920,fps=30,subs:Path|None=None,force=False)->dict:
    inputs=[Path(p).expanduser() for p in inputs]
    if len(inputs)<2: raise StitchError("stitch precisa de pelo menos 2 segmentos")
    for p in inputs:
        if not p.is_file(): raise StitchError(f"segmento não encontrado: {p}")
    out=Path(out).expanduser()
    if any(out.resolve()==p.resolve() for p in inputs): raise StitchError("saída igual a um segmento: nunca sobrescreve")
    if out.exists() and not force: raise StitchError(f"saída já existe (use --force): {out}")
    infos=[_probe(p) for p in inputs]; durs=[i["duration_s"] for i in infos]
    if crossfade<0 or crossfade>=min(durs): raise StitchError("--crossfade deve ser >=0 e menor que o menor segmento")
    parts=[]; 
    for i in range(len(inputs)):
        parts.append(f"[{i}:v]scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,crop={width}:{height},fps={fps},format=yuv420p,setsar=1[v{i}]")
        parts.append(f"[{i}:a]aresample=48000[a{i}]" if infos[i]["has_audio"] else f"anullsrc=r=48000:cl=stereo,atrim=0:{durs[i]:.3f}[a{i}]")
    vcur,acur,offset="v0","a0",durs[0]-crossfade
    for i in range(1,len(inputs)):
        if crossfade>0:
            parts.append(f"[{vcur}][v{i}]xfade=transition=fade:duration={crossfade}:offset={offset:.3f}[vx{i}]")
            parts.append(f"[{acur}][a{i}]acrossfade=d={crossfade}[ax{i}]")
        else:
            parts.append(f"[{vcur}][v{i}]concat=n=2:v=1:a=0[vx{i}]"); parts.append(f"[{acur}][a{i}]concat=n=2:v=0:a=1[ax{i}]")
        vcur,acur=f"vx{i}",f"ax{i}"; offset+=durs[i]-crossfade
    if subs:
        esc=str(Path(subs).expanduser()).replace("\\","/").replace(":","\\:").replace("'","\\'")
        parts.append(f"[{vcur}]subtitles='{esc}':force_style='FontSize=18,Alignment=2,MarginV=90'[vout]"); vcur="vout"
    cmd=["ffmpeg","-y","-v","error"]
    for p in inputs: cmd+=["-i",str(p)]
    out.parent.mkdir(parents=True,exist_ok=True)
    cmd+=["-filter_complex",";".join(parts),"-map",f"[{vcur}]","-map",f"[{acur}]","-c:v","libx264","-crf","16","-preset","medium","-c:a","aac","-b:a","192k","-movflags","+faststart",str(out)]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: raise StitchError(f"ffmpeg falhou: {r.stderr[-1500:]}")
    doc={"schema":SCHEMA,"inputs":[str(p) for p in inputs],"output":str(out),"crossfade_s":crossfade,"subs":str(subs) if subs else None,"result":_probe(out),"sha256":_sha(out)}
    man=out.with_suffix(out.suffix+".stitch.json"); man.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf8"); doc["manifest"]=str(man); return doc
def run_stitch(args:list[str])->int:
    ap=argparse.ArgumentParser(prog="simplicio-video stitch",description="Emenda segmentos (ex.: clipes de 10s) num vídeo de roteiro 30-44s com crossfade de vídeo/áudio, normalização 1080x1920 e legenda SRT opcional queimada.")
    ap.add_argument("segmentos",nargs="+"); ap.add_argument("-o","--out",required=True); ap.add_argument("--crossfade",type=float,default=0.3)
    ap.add_argument("--subs"); ap.add_argument("--force",action="store_true"); ap.add_argument("--json",action="store_true")
    try: ns=ap.parse_args(args)
    except SystemExit as e: return int(e.code or 0)
    doc=stitch([Path(p) for p in ns.segmentos],Path(ns.out),ns.crossfade,subs=Path(ns.subs) if ns.subs else None,force=ns.force)
    print(json.dumps(doc,ensure_ascii=False,indent=2) if ns.json else f"stitch: {doc['output']} ({doc['result']['duration_s']:.1f}s)")
    return 0
