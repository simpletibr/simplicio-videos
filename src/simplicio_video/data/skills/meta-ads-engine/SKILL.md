---
name: meta-ads-engine
description: Use quando o usuário pedir motor de aquisição Meta Ads, pilares @adrianowhoscale, brief de campanha, matriz de teste (ângulo → gancho → formato → oferta), plano de clone de vencedor, watchlist de concorrentes, escada de valor, funil evergreen ou launch, ou checklists de landing e pós-opt-in. Você usa `simplicio-video ads-engine` e a tool MCP `video.ads-engine` (spec determinística); combine com `awareness-level-funnels` e `drama-ad` quando o criativo for história longa.
---

# meta-ads-engine: Meta Ads como motor de aquisição

O artigo de @adrianowhoscale (Whoscale, 2026-12-29) descreve volume, pesquisa e iteração — não «três anúncios bonitos e $50/dia». Esta skill transforma os **nove pilares** em brief, validação, matriz de teste e plano de clone **sem inventar regra**: tudo vem de `data/ads_engine/` e do CLI.

Fonte: [post no X](https://x.com/adrianowhoscale/status/2137958980194316361).

## Quando usar

- «Montar acquisition engine», «brief de Meta ads», «matriz de teste de criativo», «clonar vencedor em 20 variações», «watchlist de anunciantes», «prompt de análise da concorrência».
- Combine com `awareness-level-funnels` para nível de consciência (Schwartz) e destino do CTA; com `drama-ad` se o formato for drama longo.
- **Não** use para subir campanha, gastar orçamento ou publicar: o motor só gera specs e planos.

## Os 9 pilares (ordem do artigo)

| # | Pilar | CLI spec |
|---|--------|----------|
| I | Avatar + consciência | `ads-engine pillars` + campos do brief |
| II | Oferta e escada de valor | `ads-engine ladder` |
| III | Funil certo | `ads-engine funnels` |
| IV | Pesquisa e watchlist | `checklist research` |
| V | Criativos (5 ganchos, formatos) | `ads-engine hooks`, `formats` |
| VI | Testar muito (matriz) | `ads-engine matrix` |
| VII | Clonar vencedores | `ads-engine clone-plan` |
| VIII | Pós-opt-in | `checklist post-optin` |
| IX | Padrões da concorrência | `ads-engine research-prompt` |

Liste o índice completo: `simplicio-video ads-engine pillars --json`.

## Fluxo recomendado

1. `simplicio-video ads-engine init ./cliente/campanha/ --json` — scaffold `ads-engine-brief.yaml` (só no terminal se for pasta nova; preencha com **coleta**).
2. Preencha as cinco perguntas do avatar, `awareness_level`, `offer.anchor` (price-anchor ou proof-anchor), `funnel.tipo`, watchlist e `objection_preemption`.
3. `simplicio-video ads-engine validate <brief> --json`
4. `simplicio-video ads-engine matrix <brief> --json` — ordem fixa: **angle → hook → format → offer**, uma variável por fase.
5. Após um vencedor, YAML mínimo (`angle`, `hook`, `format`, `person`, `avatar_id`) → `ads-engine clone-plan winner.yaml --count 24 --json`
6. `simplicio-video ads-engine research-prompt <brief> --advertisers 5 --json` — prompt Seção IX para LLM **fora** do motor.

## CLI (sempre `--json` para o agente)

```bash
simplicio-video ads-engine pillars --json
simplicio-video ads-engine hooks --json
simplicio-video ads-engine formats --json
simplicio-video ads-engine funnels --json
simplicio-video ads-engine ladder --json
simplicio-video ads-engine checklist landing-page --json
simplicio-video ads-engine validate campanha/ads-engine-brief.yaml --json
simplicio-video ads-engine matrix campanha/ads-engine-brief.yaml --json
simplicio-video ads-engine clone-plan winner.yaml --count 20 --json
simplicio-video ads-engine research-prompt campanha/ads-engine-brief.yaml --advertisers 5 --json
```

MCP `video.ads-engine`: `acao` = `pillars`, `hooks`, `formats`, `funnels`, `ladder`, `validate`, `matrix`, `clone-plan`, `research-prompt`, `checklist` (passe `brief_yaml` ou `winner_yaml` como texto YAML). `init` é só terminal.

## Regras fixas

- **Copy e números só da coleta**; benchmarks do artigo são referência editorial, não métricas do cliente.
- **Tráfego frio** costuma ser unaware, problem-aware ou solution-aware; product-aware e most-aware têm CTA e destino diferentes (`awareness-level-funnels`).
- **Mínimo três formatos** no brief, **pelo menos um sem rosto**.
- **Objeção na linha 1** — campo `objection_preemption` obrigatório na validação.
- **Pós-opt-in** (`thank_you_page`, `reminders`, `show_up_rate`, `follow_ups`) todos `true` no brief válido.

## Cinco arquétipos de gancho

`name-who`, `paint-scene`, `name-what-changed`, `give-order`, `lead-with-value` — exemplos reais no JSON (`ads-engine hooks --json`).

## Quatro eixos de clone

`iterate-hooks`, `change-format`, `change-person`, `change-avatar` — entre 20 e 30 variantes (`--count`).