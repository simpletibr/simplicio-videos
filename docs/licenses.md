# Licenças das dependências

<!-- Gerado por scripts/licenses.py --write (make licenses-write). Não edite à mão. -->

Scan das distribuições instaladas (`importlib.metadata`), limitado ao fecho das dependências base e do extra `test` (extras instalados por fora não entram). Allowlist: MIT, Apache-2.0, BSD, ISC, PSF-2.0, MPL-2.0 (nível de arquivo). Exceções com justificativa: `docs/licenses-exceptions.yaml`. Regras e como atualizar: `docs/host/licenses.md`.

| Pacote | Versão | Licença | Status | Onde é usado |
|---|---|---|---|---|
| attrs | 26.1.0 | MIT | permitida | jsonschema, referencing |
| execnet | 2.1.2 | MIT | permitida | pytest-xdist |
| iniconfig | 2.3.1 | MIT | permitida | pytest |
| jsonschema | 4.26.0 | MIT | permitida | simplicio-video |
| jsonschema-specifications | 2025.9.1 | MIT | permitida | jsonschema |
| packaging | 24.0 | Apache Software License OR BSD License | permitida | pytest |
| pluggy | 1.7.0 | MIT | permitida | pytest |
| Pygments | 2.21.1 | BSD-2-Clause | permitida | pytest |
| pytest | 9.2.0 | MIT | permitida | pytest-socket, pytest-xdist, simplicio-video[test] |
| pytest-socket | 0.8.1 | MIT | permitida | simplicio-video[test] |
| pytest-xdist | 3.8.0 | MIT | permitida | simplicio-video[test] |
| PyYAML | 6.0.1 | MIT | permitida | simplicio-video |
| referencing | 0.37.0 | MIT | permitida | jsonschema, jsonschema-specifications |
| rpds-py | 2026.12.2 | MIT | permitida | jsonschema, referencing |
| ruff | 0.17.3 | MIT | permitida | simplicio-video[test] |
| shellcheck_py | 0.11.0.1 | MIT | exceção | simplicio-video[test] |
| simplicio-video | 0.10.0 | AGPL-3.0-or-later | produto | produto (este repo) |
