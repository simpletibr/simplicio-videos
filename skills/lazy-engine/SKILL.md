---
name: lazy-engine
description: Cria ideias e roteiros de anúncio a partir do mecanismo do problema e de anúncios que já rodam em outros nichos. Usar quando a pessoa pedir ideia de ads, gancho, hook, ângulo novo, MUP ou mecanismo do problema, variação sem repetir, duplo sentido, juntar imagem e texto, adaptar anúncio de outro nicho, ou disser que os anúncios estão fracos ou todos iguais.
---

# Lazy Engine

Um anúncio para a pessoa quando ela sente que **está perdendo alguma coisa e descobre por quê**. Tudo aqui serve a isso. Comparação, imagem e graça ajudam depois.

```
ENTRADA → MUP → IDEIA → GANCHO → CORPO → BANCA → no ar → PLACAR
            ↑                                              │
            └──────────── o que vendeu volta ──────────────┘
```

## 0. Quem está usando?

- **Copywriter:** siga as etapas abaixo e mostre o caminho.
- **Dono do negócio, sem copy:** abra `references/modo-dono.md`. Ele responde 6 perguntas e recebe 3 anúncios, sem ver a teoria.

Não ficou claro? Pergunte: "você quer escolher os ângulos ou só receber os anúncios prontos?"

## 1. Entrada

Peça numa mensagem só: quem compra, o que vende e pra onde o botão leva, o mecanismo que a página usa, o que já rodou e o que foi reprovado, provas e histórias reais, o que não pode ser dito.

- **Sem anúncio antigo:** use 20 a 30 do nicho no lugar.
- **Sem expert:** a fonte é o dado do produto, o comprador e o diário do dono.
- **Antes de escrever, leia `base/pares/`.** São as correções de quem assina, com nota. Elas ganham de qualquer regra daqui.

## 2. MUP, o mecanismo do problema

`references/mup.md`. Sai 1 frase: "quando X, acontece Y, por isso Z", com **1 nome** e a prova. A página já tem um? Use o dela. **Sem MUP não se escreve gancho.**

## 3. Ideia

`references/emprestimo.md`. Pegue um anúncio que já roda em outro nicho, ache 3 coisas que os 2 mundos vivem igual e ligue por 1 das 4 pontes: **forma, sensação, expressão ou cena**.

Faça 10 ideias de 1 frase. Travou? `python scripts/sorteio.py`, ou os guias em `apoio/`.

**PARE.** Compare as 10 com `base/verdades.csv` pela etapa 1 de `references/banca.md` e entregue numa folha só, pra ler no papel. A pessoa escolhe 3.

## 4. Gancho

`references/gancho.md`. As 4 peças: **falta, culpado, MUP com nome e aposta**. Faça 5, cada um por uma porta.

## 5. Corpo

`references/escrita.md`. Leia 5 bons textos, escreva 5 versões do trecho mais importante, jogue a primeira fora e passe pelas 5 passadas. **1 peça inteira primeiro.** O lote vem depois que ela for aprovada.

## 6. Banca

`references/banca.md`. Ideia nova, volta cega, gancho, verdade e repetição. Reprovou em uma, volta pra etapa que ela indica.

## 7. Placar

Cada peça entra em `base/verdades.csv`. Quando rodar, anote gasto e vendas e use `python scripts/placar.py`. A próxima rodada começa pelo que vendeu.

## Regras que valem em tudo

- Primeira pessoa, na voz de quem assina. Números em algarismos.
- Sem travessão, sem "não é X, é Y", sem lista de frase curta, sem frase de efeito fechando parágrafo.
- O problema é explicado inteiro. A solução ganha nome e fica do outro lado do botão.
- Nada inventado. Faltou número, caso ou prova, escreva FALTA.
- Saúde, dinheiro e corpo: sem promessa e sem afirmar nada sobre quem assiste. Ganho em dinheiro só com prova de quem fala.
- Sensualidade fica em objeto comum, e a frase passa sem truque pra enganar filtro.

## Entrega

```
MUP: a frase, o nome, a prova (ou HIPÓTESE)
Ideias: | # | Origem | Ponte | Verdade em 1 frase | Nova, vizinha ou repetida |
Ganchos: 5, com a porta de cada um
Peça: o texto falado, limpo
Banca: o que passou e o que voltou
Confirme: tudo o que depende de alguém
```

`base/` guarda material privado. Limpe antes de publicar ou dividir esta skill.
