---
name: validar-entrega
description: Checagem obrigatória antes de qualquer número de sensoriamento remoto sair para cliente, orientador ou relatório — cruzamento com fonte independente, declaração de margem de erro, e os erros clássicos (nuvem, sazonalidade, ângulo, limite errado, dataset descontinuado). Use sempre que um script produzir um número, área, porcentagem, mapa ou classificação que vá ser apresentado a alguém.
---

# Validar antes de entregar

A regra: **nenhum número sai sem margem de erro declarada e sem cruzamento com
fonte independente.** É o que separa uma análise defensável de um mapa bonito.

O caso que fundou esta regra: numa análise de mudança num bairro de
Florianópolis, o óptico (Sentinel-2) apontou cerca de **dez vezes** mais área de
mudança do que o cruzamento com radar Sentinel-1 confirmou. O resto era nuvem e
ângulo de imageamento. Entregar o número bruto teria sido entregar um erro de
quase dez vezes.

## Checklist obrigatório

### 1. O limite da área está certo?

Usar `agente_satelite.limites` com dado oficial do IBGE, nunca contorno
aproximado.

Num teste em Florianópolis, o polígono do OpenStreetMap de um bairro tinha 67% a
mais de área que o limite oficial do IBGE. E um nome popular de bairro pode
corresponder a mais de um bairro oficial (ou a um bairro diferente do que se
imagina): confirmar **qual** bairro oficial é o pedido.

`knowledge/notes/limites-oficiais-ibge-osm.md`

### 2. O dataset ainda existe?

Datasets do Earth Engine são descontinuados todo ano. Se aparecer aviso de
deprecation, **atualizar o ID antes de confiar no número**.

Já aconteceu: Hansen `2023_v1_11` → `2025_v1_13`.

### 3. Nuvem foi mascarada?

QA60 no Sentinel-2. Sem máscara, nuvem vira "mudança".
`knowledge/notes/geoai-cloud-masking.md`

### 4. É mudança real ou é estação do ano?

Comparar maio com junho pega fenologia, não desmatamento. Duas datas embutem
todo o ruído daquelas duas cenas.

Saídas: série temporal em vez de bitemporal; comparar o mesmo mês de anos
diferentes; índice menos sensível à fenologia.

### 5. Cruzou com fonte independente?

Escolha pelo menos uma:

| Cruzamento | Elimina |
|---|---|
| **Radar Sentinel-1 × óptico** | nuvem, iluminação, ângulo solar — o mais forte que existe |
| **MapBiomas × resultado próprio** | erro de classificação |
| **Dois produtos de altura** (ETH × Meta) | viés de um sensor |
| **Série temporal × bitemporal** | ruído pontual |

### 6. A classificação tem matriz de confusão?

Matriz de confusão com acurácia do usuário e do produtor **por classe**,
acurácia global e, quando o número é área, a área estimada com intervalo de
confiança (Olofsson et al. 2014). Sem isso, quem lê não sabe em que classe pode
confiar. Kappa não: a literatura atual desaconselha (Pontius & Millones 2011),
porque não diz nada que a matriz já não diga. Se um edital exigir Kappa,
informe, mas não decida nada por ele. `knowledge/notes/geoai-avaliacao-acuracia.md`

### 7. O resultado é fisicamente plausível?

Teste de sanidade antes de qualquer coisa. Já pegou erro real: o GEDI acusou
20,2 m de altura média e máximo de 112,3 m no Centro de Florianópolis — estava
medindo **prédio**, não árvore. Resolvido com máscara de vegetação do MapBiomas
e teto de plausibilidade de 60 m.

### 8. Tem artefato de borda, água ou costa?

O AlphaEarth acusou mudança colada na costa inteira da ilha de Santa Catarina —
era maré e arrebentação. Resolvido com máscara de terra estável (NDWI < 0 nas
duas datas e erosão de 50 m). A mudança real caiu de 49 ha para cerca de 14 ha.

## O que escrever no relatório

Três frases que têm que estar lá:

1. **O número, com a margem.** "X hectares (intervalo de 95%: A a B ha), com
   acurácia do usuário de Y% para a classe mudança."
2. **Como foi validado.** "Cruzado com radar Sentinel-1; dos X ha detectados no
   óptico, Y ha confirmados nas duas fontes."
3. **O limite.** O que este resultado **não** diz. Triagem exploratória não é
   laudo, e isso tem que estar escrito.

## Se o resultado não sobreviver à validação

Diga isso, com o número. Um "o óptico exagerou dez vezes" entregue a tempo vale
mais que um relatório bonito que alguém descobre errado depois.

Referência completa de fontes de erro:
`knowledge/notes/validacao-deteccao-mudanca.md`
