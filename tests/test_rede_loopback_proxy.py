"""U22j: loopback HTTP sem proxy corporativo."""
from __future__ import annotations

import urllib.request

from simplicio_video import rede


def test_loopback_host():
    assert rede.is_loopback_host("127.0.0.1")
    assert rede.is_loopback_host("localhost")
    assert not rede.is_loopback_host("example.com")


def test_urlopen_seguro_loopback_uses_no_proxy(monkeypatch):
    class FakeOpener:
        def __init__(self, handlers):
            self.handlers = handlers
        def open(self, req, timeout=None):
            self.req = req
            class R:
                def read(self): return b"{}"
                def __enter__(self): return self
                def __exit__(self, *a): pass
            return R()
    built = []
    monkeypatch.setattr(urllib.request, "build_opener", lambda *h: (built.extend(h), FakeOpener(h))[1])
    req = urllib.request.Request("http://127.0.0.1:3900/v1/status")
    rede.urlopen_seguro(req, timeout=1)
    assert any(isinstance(h, urllib.request.ProxyHandler) for h in built)