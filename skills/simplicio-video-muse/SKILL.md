---
name: simplicio-video-muse
description: Muse chama o simplicio-videos direto (MCP stdio ou CLI --json) para finalize HD, stitch de segmentos, QA final, swap Real Oficial e voz Fish Audio.
---
# simplicio-videos para o Muse
Prefira MCP stdio (`simplicio-video mcp`): `video.finalize`, `video.stitch`,
`video.qc` cmd=final, `video.realoficial` cmd=saldo|cotacao|poll|download (swap MCP = só cotação),
`video.voice` provider=fish. CLI equivalente com `--json` em docs/muse-connector.md.
Regras: nunca sobrescrever entrada; preço na tela reprova no QA; swap só gasta com --yes no terminal
após cotação+saldo; chaves só do ambiente (FISH_API_KEY, REALOFICIAL_MCP_TOKEN/OAuth), nunca imprimir.
