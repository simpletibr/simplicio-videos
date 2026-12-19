import json, subprocess, sys
from pathlib import Path
import pytest
sys.path.insert(0, "src")
from simplicio_video import finalize, stitch, qc, realoficial, voice, mcp_server

def _clip(p: Path, dur=2, size="360x640", freq=440):
    subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i",f"testsrc2=size={size}:rate=30:duration={dur}",
                    "-f","lavfi","-i",f"sine=frequency={freq}:duration={dur}","-shortest","-c:v","libx264","-c:a","aac",str(p)],check=True)
    return p

def test_finalize_hd_manifest_e_nao_sobrescreve(tmp_path):
    src=_clip(tmp_path/"a.mp4"); doc=finalize.finalize(src)
    assert (doc["result"]["width"],doc["result"]["height"])==(1080,1920)
    assert Path(doc["manifest"]).is_file() and doc["sha256"]
    with pytest.raises(finalize.FinalizeError): finalize.finalize(src,src)
    with pytest.raises(finalize.FinalizeError): finalize.finalize(src)  # já existe

def test_stitch_crossfade(tmp_path):
    a=_clip(tmp_path/"a.mp4",2); b=_clip(tmp_path/"b.mp4",2,freq=660)
    doc=stitch.stitch([a,b],tmp_path/"out.mp4",crossfade=0.3)
    assert 3.4 < doc["result"]["duration_s"] < 4.0 and doc["result"]["width"]==1080

def test_qa_final_checks(tmp_path):
    src=_clip(tmp_path/"a.mp4"); doc=qc.qa_final(src,360,640)
    assert set(doc["checks"]) >= {"resolucao","black","freeze","silencio","loudness","preco_ocr","rosto"}
    assert doc["checks"]["resolucao"]["status"]=="pass"

def test_realoficial_cotacao_e_dry_run(tmp_path):
    assert realoficial.cotacao(39,480)["creditos"]==1443
    src=_clip(tmp_path/"a.mp4",2); foto=tmp_path/"f.jpg"; foto.write_bytes(b"x")
    doc=realoficial.swap(src,foto,height=480,yes=False)
    assert doc["dry_run"] and doc["cotacao"]["creditos"]==74

def test_fish_settings_e_sem_chave(monkeypatch):
    S=voice._settings_fish({"provider":"fish","providers":{"fish":{"reference_id":"voz1"}}})
    assert S["reference_id"]=="voz1" and S["model"]=="s2.1-pro-free"
    monkeypatch.delenv("FISH_API_KEY",raising=False)
    with pytest.raises(voice.VoiceError): voice._fish(S,"oi",Path("/tmp/x.wav"))
    assert "fish" in voice.PROVIDERS

def test_mcp_tools_novas():
    nomes=[n for n,_,_ in mcp_server.TOOLS]
    assert {"video.finalize","video.stitch","video.realoficial"} <= set(nomes)
    assert mcp_server.video_realoficial(cmd="swap",argv=["a.mp4","f.jpg","--yes"])["ok"] is False
