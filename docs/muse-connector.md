# simplicio-videos × Muse (integração direta)

O Muse chama o motor de duas formas equivalentes, sempre com JSON de saída:

## 1. MCP stdio (preferido)
```bash
simplicio-video mcp   # servidor MCP stdio; tools video.*
```
Tools dos 5 gaps: `video.finalize`, `video.stitch`, `video.qc` (`cmd=final|congelado`),
`video.realoficial` (`cmd=saldo|cotacao|swap|poll|download`; swap pelo MCP é só cotação —
gastar com `--yes` é terminal), `video.voice` com `provider=fish` (voz clonada Fish Audio).

Exemplos de chamada MCP:
- `video.finalize {mp4: "/abs/entrada.mp4"}` → HD 1080x1920 + manifest, nunca sobrescreve.
- `video.stitch {segmentos: ["/abs/s1.mp4","/abs/s2.mp4","/abs/s3.mp4"], out: "/abs/roteiro.mp4"}`
- `video.qc {cmd: "final", argv: ["/abs/final.mp4"]}` → gate preço OCR/rosto/black/freeze/silêncio/loudness.
- `video.realoficial {cmd: "saldo"}` → conta/créditos, não gasta. `{cmd:"cotacao", argv:["/abs/v.mp4","--height","480"]}`.

## 2. CLI com --json (mesmo código)
```bash
simplicio-video finalize entrada.mp4 --json
simplicio-video stitch s1.mp4 s2.mp4 s3.mp4 -o roteiro.mp4 --json
simplicio-video qc final roteiro.mp4 --json
simplicio-video realoficial saldo --json
simplicio-video realoficial cotacao video.mp4 --height 480 --json
simplicio-video realoficial swap video.mp4 foto.jpg --height 720 --yes --json   # só terminal, gasta
simplicio-video realoficial poll MEDIA_ID --timeout 900 --json
simplicio-video realoficial download MEDIA_ID -o saida.mp4 --json
simplicio-video voice contract.yaml --provider fish   # FISH_API_KEY no ambiente
```

## Credenciais (nunca no contrato/log/manifest)
- Fish: `FISH_API_KEY` no ambiente; `voz.providers.fish.reference_id` é o id da voz clonada.
- Real Oficial: `REALOFICIAL_MCP_TOKEN` ou OAuth do OpenCode na VPS
  (`REALOFICIAL_OPENCODE_DB`, padrão `/root/.local/share/opencode/opencode.db`).

## Na VPS do Wesley
Repo em `/projetos/ai/simplicio-videos`; rode com o python do checkout ou o CLI instalado.
Fluxo top10: `finalize` → `qc final` → publicar; swap novo: `cotacao` → conferir `saldo` →
`swap --yes` no terminal → `poll` → `download` → `finalize` → `qc final`.
