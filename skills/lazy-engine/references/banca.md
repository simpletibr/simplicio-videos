
# Banca

Quem escreveu não julga. Se a ferramenta permite outra IA ou uma conversa limpa, use pra 1, 2 e 3 e mande só o que cada etapa pede. Sem isso, faça você, uma etapa por vez, e avise que o julgamento foi seu.

## 1. Ideia nova?

Mande só as frases de verdade, sem os textos: as ideias novas e a coluna `verdade` de `base/verdades.csv`. Pergunte, pra cada uma, qual antiga é a mais próxima e por quê.

| Resposta | Quer dizer | Faça |
|---|---|---|
| **Repetida** | Mesma perda e mesmo motivo | Descarte, ou volte ao MUP |
| **Vizinha** | Mesma perda, outro motivo | Fica 1 por lote |
| **Nova** | Outra perda ou outro motivo | Segue |

Compare também as novas entre si. 10 ideias com a mesma perda são 1 ideia com 10 roupas. Script de palavra não pega isso.

## 2. Volta cega

Mande só a peça pronta e pergunte: "o que essa pessoa está perdendo, e por quê, segundo o texto?". A resposta tem que bater com o MUP. Não bateu, volte pro gancho.

## 3. Gancho

Mande só as 3 primeiras frases e peça pra marcar: falta, culpado, mecanismo, aposta. Faltou 1, conserte. Faltaram 2, escreva outro por outra porta.

## 4. Verdade

Liste toda afirmação do texto numa tabela: a frase, de onde veio, quem confirma. Número com data. Caso com autorização. Linha vazia vira FALTA e a peça não sobe.

## 5. Repetição e cópia

`python scripts/repeticao.py nova.txt pasta_ou_json`, 2 vezes:
- contra o que já rodou, pra ver palavra gasta;
- contra os 5 textos lidos e o anúncio de origem, pra garantir que nada foi copiado.

## Resultado

| Etapa | Passou? | Se não, volta pra |
|---|---|---|
| Ideia | | 2 ou 3 |
| Volta cega | | 4 |
| Gancho | | 4 |
| Verdade | | quem assina |
| Repetição | | 5 |
