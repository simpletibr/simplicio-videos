# Licenças das dependências

<!-- Gerado por scripts/licenses.py --write (make licenses-write). Não edite à mão. -->

Scan das distribuições instaladas (`importlib.metadata`), limitado ao fecho das dependências base e do extra `test` (extras instalados por fora não entram). Allowlist: MIT, Apache-2.0, BSD, ISC, PSF-2.0, MPL-2.0 (nível de arquivo). Exceções com justificativa: `docs/licenses-exceptions.yaml`. Regras e como atualizar: `docs/host/licenses.md`.

| Pacote | Versão | Licença | Status | Onde é usado |
|---|---|---|---|---|
| ansible | 9.2.0 | GPL-3.0-or-later | negada | — |
| ansible-core | 2.16.3 | GPLv3+ | negada | ansible |
| argcomplete | 3.1.4 | Apache Software License | permitida | — |
| blinker | 1.7.0 | MIT License | permitida | — |
| cryptography | 41.0.7 | Apache-2.0 OR BSD-3-Clause | permitida | PyJWT[crypto], PyJWT[dev], ansible-core, dnspython[dnssec], urllib3[secure] |
| dbus-python | 1.3.2 | Expat (MIT/X11) | permitida | — |
| distro | 1.9.0 | Apache License, Version 2.0 | permitida | — |
| dnspython | 2.6.1 | ISC | permitida | — |
| httplib2 | 0.20.4 | MIT | permitida | — |
| Jinja2 | 3.1.2 | BSD-3-Clause | permitida | ansible-core, pyparsing[diagrams] |
| launchpadlib | 1.11.0 | LGPL v3 | negada | — |
| lazr.restfulclient | 0.14.6 | LGPL v3 | negada | — |
| lazr.uri | 1.0.6 | LGPL v3 | negada | — |
| MarkupSafe | 2.1.5 | BSD-3-Clause | permitida | — |
| netaddr | 0.8.0 | BSD License | permitida | — |
| numpy | 1.26.4 | BSD License | permitida | — |
| oauthlib | 3.2.2 | BSD | permitida | — |
| packaging | 24.0 | Apache Software License OR BSD License | permitida | ansible-core, resolvelib[examples], resolvelib[test] |
| pip | 24.0 | MIT | permitida | — |
| PyGObject | 3.48.2 | GNU LGPL | negada | — |
| PyJWT | 2.7.0 | MIT | permitida | — |
| pyparsing | 3.1.1 | MIT License | permitida | httplib2 |
| python-apt | 2.7.7+ubuntu5.3 | GNU GPL | negada | — |
| PyYAML | 6.0.1 | MIT | permitida | ansible-core |
| resolvelib | 1.0.1 | ISC License | permitida | ansible-core |
| setuptools | 68.1.2 | MIT License | permitida | wheel[test] |
| six | 1.16.0 | MIT | permitida | — |
| toml | 0.10.2 | MIT | permitida | — |
| urllib3 | 2.0.7 | MIT License | permitida | — |
| wadllib | 1.3.6 | LGPL v3 | negada | — |
| wheel | 0.42.0 | MIT License | permitida | argcomplete[test], dnspython[dev] |
| xmltodict | 0.13.0 | MIT | permitida | — |
| yq | 3.1.0 | Apache Software License | permitida | — |
