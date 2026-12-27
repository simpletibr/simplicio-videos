from simplicio_video import video_recipes as vr


def test_shorts_social_recipe():
    doc = vr.recipe_shorts_social(fonte="long.mp4", out_dir="/tmp/out", transcript="/tmp/w.json", caption="Hi",
                                  targets=["tiktok=@x"])
    assert doc["schema"] == vr.SCHEMA_SHORTS_SOCIAL
    assert any("social plan" in s["cmd"] for s in doc["steps"])


def test_creator_idioma_recipe():
    doc = vr.recipe_creator_idioma(fonte="v.mp4", out_dir="/tmp/dub")
    assert doc["schema"] == vr.SCHEMA_DUB
    cmds = " ".join(s["cmd"] for s in doc["steps"])
    assert "mask" in cmds and "voice-track" in cmds