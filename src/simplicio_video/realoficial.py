"""Real Oficial: MCP remoto (https://api.realoficial.com.br/mcp) + cliente swap (Xablau).

Comandos: config|check (legado), saldo (ro_get_account, sem gastar), cotacao (créditos por
segundo/resolução, sem rede), swap (upload+estimate; só gasta com --yes), poll (ro_list_media),
download (media_url antes de expirar). Token: REALOFICIAL_MCP_TOKEN no ambiente ou credencial
OAuth do OpenCode na VPS (REALOFICIAL_OPENCODE_DB); nunca impresso nem gravado em manifest.
"""
from __future__ import annotations
import argparse, json, os, shutil, sqlite3, time, urllib.error, urllib.request
from pathlib import Path
REALOFICIAL_MCP_URL = "https://api.realoficial.com.br/mcp"
MCP_CONFIG = {"mcpServers": {"realoficial": {"command": "npx", "args": ["-y", "mcp-remote", REALOFICIAL_MCP_URL]}}}
CREDITOS_POR_S = {480: 37, 720: 55}  # medido 19/12/2026 (Xablau Lite)
class RealOficialError(Exception): pass

def cotacao(duracao_s: float, height: int = 720) -> dict:
    taxa = CREDITOS_POR_S.get(height)
    if taxa is None: raise RealOficialError(f"altura sem cotação conhecida: {height} (use 480 ou 720)")
    return {"duracao_s": round(duracao_s,2), "height": height, "creditos_por_s": taxa, "creditos": int(round(duracao_s*taxa))}

def _token() -> str:
    tok = os.environ.get("REALOFICIAL_MCP_TOKEN","").strip()
    if tok: return tok
    db = os.environ.get("REALOFICIAL_OPENCODE_DB","/root/.local/share/opencode/opencode.db")
    try:
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        row = c.execute("select value from credential where label='realoficial' order by time_updated desc limit 1").fetchone()
        if row: return json.loads(row[0])["access"]
    except Exception: pass
    raise RealOficialError("sem token Real Oficial: defina REALOFICIAL_MCP_TOKEN ou autorize o OAuth (opencode mcp auth realoficial)")

class MCP:
    def __init__(self, token: str|None=None, url: str=REALOFICIAL_MCP_URL):
        self.token = token or _token(); self.url=url; self.session=None; self.i=0
    def _post(self, obj, timeout=180):
        req = urllib.request.Request(self.url, data=json.dumps(obj).encode(), method="POST", headers={
            "Content-Type":"application/json","Accept":"application/json, text/event-stream",
            "Authorization":"Bearer "+self.token,"MCP-Protocol-Version":"2025-03-26",
            **({"Mcp-Session-Id":self.session} if self.session else {})})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                sid = r.headers.get("Mcp-Session-Id") or r.headers.get("mcp-session-id")
                if sid: self.session=sid
                return r.status, r.read().decode("utf-8","replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8","replace")
    def call(self, method, params=None, timeout=180):
        self.i+=1; status, body = self._post({"jsonrpc":"2.0","id":self.i,"method":method,"params":params or {}}, timeout)
        msgs=[]
        for line in body.splitlines():
            if line.strip().startswith("data:"):
                try: msgs.append(json.loads(line.strip()[5:]))
                except ValueError: pass
        if not msgs and body.strip():
            try: msgs=[json.loads(body)]
            except ValueError: pass
        return status, msgs, body[:500]
    def initialize(self):
        self.call("initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"simplicio-video","version":"1.0"}})
        self._post({"jsonrpc":"2.0","method":"notifications/initialized"},30)
    def tool(self, name, args=None, timeout=300) -> dict:
        _st, msgs, raw = self.call("tools/call",{"name":name,"arguments":args or {}},timeout)
        if not msgs: raise RealOficialError(f"{name}: sem resposta ({raw})")
        msg=msgs[-1]
        if "error" in msg: raise RealOficialError(f"{name}: {json.dumps(msg['error'])[:600]}")
        res=msg.get("result",{})
        if isinstance(res.get("structuredContent"),dict): return res["structuredContent"]
        txt=" ".join(c.get("text","") for c in res.get("content",[]) if isinstance(c,dict))
        try: return json.loads(txt)
        except ValueError: return {"_text":txt}
    def upload(self, path: Path, ctype: str) -> str:
        res=self.tool("ro_start_upload",{"content_type":ctype,"size_bytes":path.stat().st_size})
        url, uid = res.get("upload_url") or res.get("url"), res.get("upload_id") or res.get("id")
        if not url or not uid: raise RealOficialError(f"ro_start_upload sem url/id: {json.dumps(res)[:400]}")
        headers=dict(res.get("upload_headers") or res.get("headers") or {})
        if not any(k.lower()=="content-type" for k in headers): headers["Content-Type"]=ctype
        req=urllib.request.Request(url,data=path.read_bytes(),method="PUT",headers=headers)
        with urllib.request.urlopen(req,timeout=300) as r:
            if r.status>=300: raise RealOficialError(f"upload PUT {r.status}")
        self.tool("ro_complete_upload",{"upload_id":uid}); return uid

def saldo(mcp: MCP|None=None) -> dict:
    m=mcp or MCP(); m.initialize(); return {"assinatura": m.tool("ro_get_account",{"section":"subscription"}), "workspace": m.tool("ro_get_account",{"section":"workspace"}), "quem": m.tool("ro_whoami")}

def swap(video: Path, foto: Path, target="main character", height=720, yes=False, mcp: MCP|None=None) -> dict:
    from .finalize import _probe
    dur=_probe(Path(video))["duration_s"]; quote=cotacao(dur,height)
    if not yes:
        return {"dry_run":True,"cotacao":quote,"nota":"sem --yes nada é enviado nem gasto"}
    m=mcp or MCP(); m.initialize()
    vid=m.upload(Path(video),"video/mp4"); pid=m.upload(Path(foto),"image/jpeg")
    args={"mode":"swap","video_upload_id":vid,"characters":[{"photo_upload_id":pid,"target":target}],"height":height}
    est=m.tool("ro_estimate_xablau",args)
    quote_id=est.get("quote_id") or est.get("estimate_id") or est.get("id")
    if not quote_id: raise RealOficialError(f"ro_estimate_xablau sem quote_id: {json.dumps(est)[:400]}")
    confirm=m.tool("ro_confirm_spend",{"quote_id":quote_id,"confirm":True,"accept_terms":["ai_video_terms","person_photo","xablau_terms"]})
    return {"dry_run":False,"cotacao":quote,"estimate":est,"confirm":confirm}

def poll(media_id: str, mcp: MCP|None=None, timeout_s=0, interval_s=20) -> dict:
    m=mcp or MCP(); m.initialize(); deadline=time.time()+timeout_s
    while True:
        res=m.tool("ro_list_media",{"ids":[media_id]})
        txt=json.dumps(res).lower()
        if timeout_s==0 or "completed" in txt or "failed" in txt or time.time()>=deadline: return res
        time.sleep(interval_s)

def download(media_id: str, out: Path, mcp: MCP|None=None) -> dict:
    res=poll(media_id,mcp)
    def find(o):
        if isinstance(o,dict):
            for k,v in o.items():
                if k in ("media_url","url","download_url") and isinstance(v,str) and v.startswith("http"): return v
                r=find(v)
                if r: return r
        if isinstance(o,list):
            for v in o:
                r=find(v)
                if r: return r
    url=find(res)
    if not url: raise RealOficialError(f"media_url não encontrada para {media_id}: {json.dumps(res)[:400]}")
    out=Path(out); out.parent.mkdir(parents=True,exist_ok=True)
    with urllib.request.urlopen(url,timeout=300) as r: out.write_bytes(r.read())
    return {"media_id":media_id,"output":str(out),"bytes":out.stat().st_size}

def run_realoficial(args: list[str]) -> int:
    first = args[0] if args else "config"
    if first in ("-h","--help","help"):
        print("Real Oficial (MCP remoto)\n  simplicio-video realoficial config|check\n"
              "  simplicio-video realoficial saldo --json            # ro_get_account (não gasta)\n"
              "  simplicio-video realoficial cotacao VIDEO --height 480|720 --json\n"
              "  simplicio-video realoficial swap VIDEO FOTO [--height 720] [--yes] --json   # sem --yes: só cotação\n"
              "  simplicio-video realoficial poll MEDIA_ID [--timeout 900] --json\n"
              "  simplicio-video realoficial download MEDIA_ID -o saida.mp4 --json")
        return 0
    if first=="config": print(json.dumps(MCP_CONFIG,indent=2)); return 0
    if first=="check":
        if not shutil.which("npx"): raise RealOficialError("npx não encontrado no PATH (necessário para mcp-remote).")
        print(f"ok: npx presente; MCP em {REALOFICIAL_MCP_URL}"); return 0
    ap=argparse.ArgumentParser(prog=f"simplicio-video realoficial {first}")
    if first=="saldo":
        ap.add_argument("--json",action="store_true"); ns=ap.parse_args(args[1:]); doc=saldo()
    elif first=="cotacao":
        ap.add_argument("video"); ap.add_argument("--height",type=int,default=720); ap.add_argument("--json",action="store_true"); ns=ap.parse_args(args[1:])
        from .finalize import _probe; doc=cotacao(_probe(Path(ns.video))["duration_s"],ns.height)
    elif first=="swap":
        ap.add_argument("video"); ap.add_argument("foto"); ap.add_argument("--target",default="main character")
        ap.add_argument("--height",type=int,default=720); ap.add_argument("--yes",action="store_true"); ap.add_argument("--json",action="store_true"); ns=ap.parse_args(args[1:])
        doc=swap(Path(ns.video),Path(ns.foto),ns.target,ns.height,ns.yes)
    elif first=="poll":
        ap.add_argument("media_id"); ap.add_argument("--timeout",type=int,default=0); ap.add_argument("--json",action="store_true"); ns=ap.parse_args(args[1:])
        doc=poll(ns.media_id,timeout_s=ns.timeout)
    elif first=="download":
        ap.add_argument("media_id"); ap.add_argument("-o","--out",required=True); ap.add_argument("--json",action="store_true"); ns=ap.parse_args(args[1:])
        doc=download(ns.media_id,Path(ns.out))
    else: raise RealOficialError(f"subcomando desconhecido: {first} (config|check|saldo|cotacao|swap|poll|download)")
    print(json.dumps(doc,ensure_ascii=False,indent=2,default=str)); return 0
