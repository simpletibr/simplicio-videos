---
name: awareness-level-funnels
description: Use quando o usuário pedir vídeos, criativos ou variações de anúncio para públicos em níveis diferentes de consciência (frio, morno, quente; unaware, problem aware, solution aware, most aware), ou pedir para não mandar todo mundo para a mesma página ou o mesmo CTA. Você classifica o público de cada vídeo, escolhe gancho, estrutura, ritmo, visual e CTA do funil correspondente (4 funis, um por nível) e registra o nível e o destino no spec, mantendo o contrato e o render determinísticos do simplicio-video.
---

# awareness-level-funnels: um funil e um vídeo para cada nível de consciência

A ideia central: **não mande todo mundo para a mesma página.** Quem nunca ouviu falar do problema, quem já sente a dor, quem já conhece soluções e quem já conhece a oferta precisam de anúncios, ofertas de entrada e chamadas diferentes. Esta skill transforma essa ideia numa receita fixa para escrever specs e variações de vídeo no simplicio-video.

Regra de temperatura da fonte: **público frio recebe algo grátis. Público morno recebe um formulário. Público quente recebe o preço.**

## Quando usar
- "Faça variações para público frio e quente", "um vídeo para quem não conhece o problema", "criativos por nível de consciência", "cada anúncio leva para um destino diferente".
- Ao montar um lote de variações de um criativo campeão: separe as variações por nível em vez de trocar só o gancho.
- Não use para publicar ou subir campanha: o motor só gera o arquivo; publicar e gastar dependem de outra camada e do sim explícito do usuário.
- Para o método deep de roteiro, combine com `deep-product` (produto) ou `deep-service` (serviço); o contrato e o render seguem a skill `simplicio-video`.

## Os 4 funis da fonte

| Nível | Temperatura | Fluxo | O que o anúncio faz (ângulo da fonte) | Próximo passo |
|---|---|---|---|---|
| **Unaware** (não sabe do problema) | Frio | Meta ads → anúncio → curso grátis → follow-up (ligações e mensagens) | Não vende nada. Faz uma pergunta que a maioria não sabe responder e nomeia o problema pela pessoa. Exemplo da fonte: "Quick question. How do you pay your salesperson right now..."; ângulo anotado: "most owners are winging comp." Anúncio nº 2 dos 395 anúncios ativos. | Página do curso grátis com formulário (nome); o consentimento do formulário permite ligação, mensagem e e-mail de follow-up. |
| **Problem aware** (sabe do problema) | Frio | Meta ads → anúncio → quiz → página de obrigado → ligação | Nomeia a dor na primeira linha e dá 3 causas possíveis. A pessoa reconhece a dela, e o quiz promete a solução. Exemplo: "Are you struggling to scale? To scale, you need one of these three things...". O quiz teve 2.002 anúncios apontando para ele desde março de 2025. | Quiz que entrega algo personalizado ("Personalized roadmap in under 30 seconds"); a página de obrigado convida a ver se a pessoa se encaixa ("see if you're a fit") e leva à ligação de vendas. |
| **Solution aware** (conhece soluções) | Morno | Meta ads → anúncio → frameworks grátis (opt-in) → formulário de qualificação → ligação | Pede o e-mail já na primeira linha e diz que o material grátis é "only a fraction" do que a oferta completa cobre. 577 anúncios neste funil. | Opt-in segmentado ("Business owners only"); formulário que qualifica (faturamento, sociedade, setor, tempo de conhecimento da marca); quem se qualifica agenda a ligação. |
| **Most aware** (conhece a oferta) | Quente | Meta ads → anúncio → página de vendas → preço → ligação de qualificação | Sem isca grátis. Anuncia o produto e usa escassez real. Exemplo: "the last marketing workshop sold out in 12 hours." É o anúncio nº 1 da conta na fonte. | Página de vendas com público nomeado e prazo, preço explícito, depois ligação de qualificação. |

Números, preços e contagens de anúncios acima são os que a fonte mostra (dados de dezembro de 2026); não são métricas nossas e não devem aparecer em vídeo de cliente.

## Como aplicar no simplicio-video

### 1. Classifique o público de cada vídeo
Para cada vídeo ou variação, responda: a pessoa sabe que tem o problema? Já conhece tipos de solução? Já conhece esta oferta? O nível sai desta tabela fixa:

| Sabe do problema | Conhece soluções | Conhece a oferta | Nível |
|---|---|---|---|
| não | não | não | unaware |
| sim | não | não | problem aware |
| sim | sim | não | solution aware |
| sim | sim | sim | most aware |

Se o pedido não diz o público, pergunte ao usuário ou produza uma variação por nível e deixe a escolha com ele. Não invente dados de público.

### 2. Escolha gancho, estrutura, ritmo, visual e CTA pelo nível

| Nível | Gancho (0 a 3 s) | Estrutura do roteiro | Ritmo | Visual | CTA final (destino) |
|---|---|---|---|---|---|
| unaware | Pergunta curiosa ou cena do dia a dia que revela um problema que a pessoa ainda não nomeou; sem produto e sem preço. | Pergunta → nome do problema → o que a pessoa ganha ao entender → convite ao conteúdo grátis. | Mais contexto, cenas que explicam; ainda assim nada parado por muito tempo. | Situação real do público, metáfora visual do problema escondido. | "Assista ao conteúdo grátis" / "Veja o passo a passo grátis". |
| problem aware | A dor dita na primeira linha, nas palavras do público. | Dor → 3 causas possíveis → "descubra qual é a sua" → convite ao diagnóstico/quiz. | Rápido, cortes nas 3 causas, uma causa por cena. | Pessoa ou cena da dor; lista visual das 3 causas. | "Faça o diagnóstico grátis" / "Descubra qual é o seu caso". |
| solution aware | Chamada direta ao público ("donos de X") e promessa de método/framework. | Para quem é → o que o material grátis entrega → que é só uma parte do método completo → convite. | Direto, menos explicação do problema, mais prova de método. | O material (framework, checklist, guia) na tela, demonstração do método. | "Baixe os frameworks grátis" / "Peça o material". |
| most aware | Anúncio direto da oferta, com novidade ou condição real. | Oferta → o que inclui → prova real → condição/prazo confirmado → CTA de compra ou conversa. | O mais curto e direto. | O produto/serviço real, condições na tela. | "Garanta o seu" / "Chame no WhatsApp" / "Veja a oferta". |

### 3. Regras fixas
- **Um nível por vídeo.** Não misture "conteúdo grátis" e "preço" no mesmo criativo.
- **CTA combina com o destino.** O CTA do vídeo aponta para o próximo passo do funil daquele nível, não para uma página única. Todo vídeo continua terminando com um CTA (regra da skill `simplicio-video`).
- **Preço só no most aware**, e só quando a coleta do cliente confirma o preço e o usuário quer preço no vídeo. Mensagens de abordagem que proíbem preço continuam valendo acima desta skill.
- **Escassez só real e confirmada** na coleta. Nada de "últimas vagas" falso ou contagem regressiva que reinicia (ver `deep-product`).
- **Segmentação por contexto, não por atributo pessoal.** Chame o público pela situação ("quem tem loja e posta pouco"), nunca por característica pessoal ("você tem mais de 40?").
- **Copy só da coleta do cliente:** números, resultados, prazos e condições só com confirmação registrada.
- **Registre no spec:** anote `nivel_consciencia`, `funil` e `destino_cta` no brief/spec ou no arquivo da variação, para que outra pessoa ou modelo reproduza a escolha. O contrato do motor não muda.
- **Nada é publicado** sem o sim explícito do usuário.

### 4. Checklist antes de entregar
- [ ] Cada vídeo tem um nível definido e registrado.
- [ ] Gancho, estrutura e CTA batem com a linha do nível.
- [ ] Vídeos de níveis diferentes não levam ao mesmo destino, a menos que o usuário peça.
- [ ] Preço só aparece em most aware e confirmado.
- [ ] Nenhuma escassez ou número inventado; nenhuma segmentação por atributo pessoal.
- [ ] O lote cobre os níveis pedidos; diga ao usuário quais níveis ficaram sem vídeo.

## Fonte
- Adriano (perfil `adrianowhoscale` no X), post no X de 2026-12-10 (20:27, horário de Brasília): "Hormozi doesn't send everyone to the same page. He runs 4 funnels at the same time, one for each level of awareness". https://x.com/i/status/2131169055247659344
- Os detalhes de cada funil (ângulo do anúncio, páginas, formulário, contagens) vêm das 4 imagens do post, uma por nível. Os níveis de consciência seguem a escala clássica de Eugene Schwartz (unaware, problem aware, solution aware, product/most aware).
