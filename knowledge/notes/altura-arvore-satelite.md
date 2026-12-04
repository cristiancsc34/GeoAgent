# Altura de árvore/dossel por satélite — métodos e margem de erro (verificada)
Fonte: pesquisa multiagente 2026-07-24 com verificação adversarial contra
fontes primárias (papers originais + catálogo GEE). Não vem dos 3 livros de referência
— é conhecimento externo, cada RMSE conferido na publicação de origem.

[x] fontes verificadas — números conferidos nas publicações de origem; os métodos não foram rodados de ponta a ponta neste repositório

## Verdade de partida
**Erro zero por satélite não existe.** Todo satélite ESTIMA ou AMOSTRA altura;
nenhum mede árvore por árvore com o solo por baixo. Sub-métrico (RMSE 0,3-1,25 m)
só com LiDAR aerotransportado (ALS), drone-LiDAR ou campo — nenhum é satélite.
Tudo abaixo é altura de DOSSEL (topo da vegetação por pixel/pegada), não altura
de árvore individual.

## Tabela — margens de erro VERIFICADAS na fonte primária

| Método | Resolução | No GEE? | RMSE verificado | Observação |
|---|---|---|---|---|
| **GEDI L2A** (LiDAR NASA, medida física) | pegada 25 m, amostrado | Sim, OFICIAL `LARSE/GEDI/GEDI02_A_002_MONTHLY` | **~1,6-5,8 m** conforme relevo (operacional 4,4 m; Amazônia 5,33 m; encosta íngreme 5,8 m) | melhor dado direto no GEE, mas amostrado (buracos entre trilhas) |
| **Pauls 2024** (Google, GEDI+Sentinel) | 10 m | Não confirmado (roda PyTorch) | **MAE 2,43 / RMSE 4,73 m** | menor erro wall-to-wall reportado hoje |
| **Estéreo VHR** (Pléiades) DSM−DTM | 0,5 m | Parcial (ArcticDEM não cobre BR) | **2,3 m plano / 3,1 m semi-montanhoso** (Brasil, eucalipto) | pago + exige DTM de ALS (quase nunca existe sob Mata Atlântica) |
| **Meta/WRI (Tolan 2024)** RGB Maxar + IA | 1 m | Sim, comunidade `projects/sat-io/open-datasets/facebook/meta-canopy-height` | global 4,4 m, mas **Mata Atlântica (SP) 7,3 m** | resolução linda, erro quase dobra no nosso bioma |
| **Lang 2023 (ETH)** GEDI+Sentinel-2 | 10 m | Sim, comunidade `users/nlang/ETH_GlobalCanopyHeight_2020_10m_v1` (+ banda SD de incerteza) | **7,8-7,9 m vs LiDAR aéreo** (6,0 vs GEDI é otimista) | paper NÃO reporta MAE; tem incerteza por pixel |
| **Potapov 2021 (GLAD)** GEDI+Landsat | 30 m | Sim, comunidade `users/potapovpeter/GEDI_V27` | **9-12 m** (satura dossel >30 m) | pior para Mata Atlântica madura; só contexto regional |
| **Comprimento de sombra** (foto VHR) | submétrica | Não (imagem paga) | RMSE 3,84 m **só edifícios ≤30 m** | serve p/ árvore urbana ISOLADA, não dossel fechado |

⚠️ Números otimistas (2,4-2,8 m) foram validados CONTRA O PRÓPRIO GEDI, que já
tem ~5 m de ruído — erro real contra campo é maior. Para Mata Atlântica costeira
de Floripa (dossel alto, denso, encosta), assumir o LADO ALTO de cada faixa.

## Ranking por menor erro (dossel)
0. [não é satélite] ALS/drone-LiDAR/campo — RMSE 0,3-1,25 m — único caminho p/ erro baixo real e p/ árvore individual.
1. Estéreo VHR — 2,3-3,1 m — mas pago e depende de DTM que não existe aqui.
2. Pauls 2024 — 4,73 m — melhor wall-to-wall, disponibilidade GEE não confirmada.
3. GEDI L2A — ~4-6 m em floresta tropical — melhor dado direto no GEE.
4. Meta 1 m — 4,4 global / ~7,3 na Mata Atlântica.
5. Lang 10 m — 6-9 m.
6. Potapov 30 m — 9-12 m.

## Recomendação p/ Floripa/Mata Atlântica (implementar no GEE)
**Passo 1 — GEDI L2A como verdade local:** `LARSE/GEDI/GEDI02_A_002_MONTHLY`,
banda `rh95`/`rh98` (mais estáveis que rh100 em encosta). Filtrar
`quality_flag=1`, `degrade_flag=0`, sensibilidade `>0,95`, feixes de POTÊNCIA,
aquisição NOTURNA — reduz muito o erro. É o único asset oficial curado pelo Google.
**Passo 2 — cobertura contínua:** detalhe fino → Meta 1 m (esperar RMSE ~4-7 m
em Floripa, não os 2,8 do título); mapa suave com incerteza → Lang 10 m + banda SD.
**Evitar Potapov 30 m** como produto final (satura dossel alto).
**Margem honesta a reportar:** dossel na Mata Atlântica de encosta = **RMSE 4-8 m**
conforme produto e declividade. Não prometer menos sem LiDAR próprio.

## Como REDUZIR o erro (calibração local — onde se agrega valor)
1. Coletar pegadas GEDI filtradas na AOI = verdade de referência.
2. Amostrar o produto contínuo (Meta/Lang) nos mesmos pontos.
3. Ajustar correção: regressão linear `altura_GEDI ~ a·produto + b` (corrige viés/
   escala), ou Random Forest incluindo DECLIVIDADE (Copernicus DEM) + Sentinel-1/2
   — declividade é a maior fonte de erro aqui.
4. Validação cruzada ESPACIAL (blocos, não aleatório); reportar RMSE + MAE + viés
   juntos.
5. Qualquer ALS local (drone/prefeitura/manejo) = verdade absoluta p/ checar.
Ganho realista: −1 a 2 m de RMSE frente ao produto global cru. Não zera o erro —
entrega um número SEU, medido e defensável.

## Assets — resumo
- OFICIAL Google: `LARSE/GEDI/GEDI02_A_002_MONTHLY` (só este é curado; confiável)
- Comunidade (podem sair do ar — espelhar se for produção):
  `projects/sat-io/open-datasets/facebook/meta-canopy-height`,
  `users/nlang/ETH_GlobalCanopyHeight_2020_10m_v1` (+ `...SD...`),
  `users/potapovpeter/GEDI_V27`

Fontes-chave: Dubayah et al. 2020 (GEDI); Lang et al. 2023 (Nature Ecol Evol,
arXiv 2204.08322); Potapov et al. 2021 (RSE); Tolan et al. 2024 (RSE/Meta);
Pauls et al. 2024 (ICML, arXiv 2406.01076).
