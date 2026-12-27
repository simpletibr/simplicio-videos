---
name: drama-ad
description: Use quando o usuário pedir drama ad, microdrama, movie ad, história de vendas longa para Meta, roteiro em nove partes, mecanismo com dois ou três ingredientes, validação antes de enviar ou lançar, notas de revisão por segundo ou remix de um drama vencedor. Você usa `simplicio-video drama` e a tool MCP `video.drama` (spec determinística de @CEO_Vlad); o contrato HyperFrames e o render seguem a skill `simplicio-video`.
---

# drama-ad: anatomia de drama ad que vende no Meta

Drama ad mantém a pessoa na história um ou dois minutos antes do produto; quem assiste até o fim é quem o algoritmo aprende a buscar. Esta skill transforma a anatomia em roteiro, checklist e plano de testes **sem inventar regra**: tudo vem do pacote `data/drama/` e do CLI.

## Quando usar
- "Roteiro de drama", "microdrama", "movie ad", "história estilo novela para suplemento/skincare", "validar roteiro drama", "notas por segundo na edição".
- Para **produção animada ou chat na tela**, escolha o formato (`cartoon-drama`, `text-message-drama`) no mesmo arco narrativo.
- Combine com `simplicio-video-trilhas` se a entrega for Toonflow ou outra trilha externa; combine com `awareness-level-funnels` para não mandar todo mundo ao mesmo destino.
- Não use para gastar em anúncio ou postar: orçamento e CTR no playbook são **metadados de referência**; gastar e publicar ficam fora do motor.

## As 9 partes (ordem fixa)

| Parte | Janela | O que faz |
|---|---|---|
| Cold open | 0–3 s | Começo no meio da ação; primeira linha gera pergunta |
| Setup | 3–15 s | Quem e onde, sem backstory |
| Wound | 15–30 s | Problema **mostrado** |
| Escalation | 30–50 s | Piora; o que está em jogo |
| Discovery | 50–65 s | Produto entra por uma **pessoa** |
| Mechanism | 65–90 s | **2–3** ingredientes ou razões, explicados |
| Turn | 90–105 s | Mudança **visível** (mudo no celular) |
| Payoff | 105–120 s | História fecha **antes** da oferta |
| Close | últimos 10 s | Produto, oferta, CTA na voz da história |

Liste detalhes e anti-padrões: `simplicio-video drama anatomy list --json`.

## CLI (sempre com `--json` para o agente)

```bash
simplicio-video drama template > roteiro.txt
simplicio-video drama validate roteiro.txt --formato movie-ad --json
simplicio-video drama checklist submit --json
simplicio-video drama checklist launch --json
simplicio-video drama notes validate notas.txt --json
simplicio-video drama plan roteiro.txt --wound "calor no trabalho" --json
simplicio-video drama formats list --json
simplicio-video drama blueprints show skincare --json
simplicio-video drama playbook --json
```

MCP: `video.drama` com `grupo` = `anatomy`, `formats`, `blueprints`, `template`, `validate`, `checklist`, `notes`, `plan`, `playbook`.

## Roteiro obrigatório

1. Linhas `REFERENCE:` e `BRIEF:` no topo.
2. Seções `[COLD OPEN]` … `[CLOSE]` (nomes exatos em inglês, como no modelo).
3. Para **microdrama** ou **text-message-drama**, use `validate --formato <id>`: menos seções obrigatórias, mas nunca pule o close.

Modelo em branco: `simplicio-video drama template`.

## Checklists

- **Antes de enviar** (`checklist submit`): pergunta na primeira linha, problema mostrado, stakes, produto por pessoa, mechanism 2–3 itens, turn óbvio sem som, payoff antes da oferta.
- **Antes de lançar** (`checklist launch`): rosto consistente, áudio do ambiente, reação na linha certa, legenda nativa, mesma voz até o fim.

## Notas de revisão

Uma linha = um segundo + um problema concreto. Exemplos válidos:
- `second 28, she looks too young`
- `41s: husband's line comes in early`

Rejeite notas vagas ("make it feel more real"). Valide com `drama notes validate`.

## Testes e variantes

Playbook (referência, não executa gasto):
- **$20/dia**; cortar se não der **2x** até **$150** de gasto.
- Testes: ângulo/ferida, cold open, elenco novo após **5 dias** de queda de CTR, remix nos **4 formatos**.

`drama plan` gera o plano de variantes + testes a partir de um roteiro **movie-ad** válido.

## Cinco blueprints verticais

`skincare`, `gut-health`, `energy`, `weight`, `joints` — mesma estrutura, ferida e payoff diferentes; o mechanism sempre vem da coleta do produto real (`simplicio-video` intake/coleta).

## Regras fixas
- Fatos do produto só da **coleta** do cliente; não invente ingrediente, resultado ou depoimento.
- Não prometa resultado garantido nem use escassez falsa.
- Registre `formato_drama`, `ferida` e `referencia` no brief/spec do vídeo para outro agente continuar.
- Nada é publicado nem gasto sem o sim explícito do usuário.

## Fonte
- @CEO_Vlad, "The Anatomy Of A Drama Ad That Prints Money On Meta", post no X de 2026-12-26: https://x.com/i/status/2136936041042882965