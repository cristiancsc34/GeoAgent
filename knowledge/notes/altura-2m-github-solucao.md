# Altura de dossel em ≤2 m — solução de repositório + dataset medido (verificado)
Fonte: pente-fino multiagente 2026-07-25, 27 candidatos → 14 verificados abrindo
cada URL. Cada repo/dataset foi conferido (existe, resolução real, código/pesos,
licença, RMSE tropical). Não vem dos 3 livros de referência — conhecimento externo verificado.

[x] fontes verificadas — cada repositório e dataset conferido na fonte; o modelo não foi rodado neste repositório

## Objetivo
Substituir o GEDI (amostrado, ~4-6 m de erro, pontual) por um mapa CONTÍNUO de
altura de dossel com grid ≤2 m, e ter um dataset de altura MEDIDA (LiDAR) para
validar/calibrar.

## 1) MELHOR repositório (gera o mapa em ≤2 m)

**Meta HighResCanopyHeight (Tolan et al. 2024)** — o mais pronto para usar
- Repo: https://github.com/facebookresearch/HighResCanopyHeight
- Resolução: ~1 m (herda o GSD do mosaico Maxar de entrada). Bem abaixo de 2 m.
- Licença: **Apache 2.0** (aberta, comercial), `inference.py` incluso, pesos
  abertos (SSLhuge ~2,9 GB, versões comprimidas 400-750 MB). Backbone DINOv2
  ViT-Huge + decoder DPT, roda sobre RGB.
- Validado contra LiDAR aéreo (ALS) incluindo São Paulo (Brasil) no paper.
- ⚠️ Limitações reais: **satura em ~30-35 m e subestima dossel alto** (MAE
  independente ~4,7 m no trópico); precisa de GPU boa (ViT-Huge); melhor
  resultado exige mosaico Maxar (pago); a correção de escala GEDI do paper NÃO
  está no código liberado.

**Evolução (menos saturação): Meta/WRI CHMv2 — DINOv3 Sat-L**
- Repo: https://github.com/facebookresearch/dinov3 · pesos:
  https://huggingface.co/facebook/dinov3-vitl16-chmv2-dpt-head
- ~1 m; corrige parte da saturação em copa alta (≥30 m) da v1.
- Contra ALS global MAE 3,0 m / R² 0,86; contra GEDI no trópico RMSE 6,4 / MAE 3,1.
- Licença DINOv3 (gratuita mas *gated* — aceitar termos na Meta antes de baixar).

**Atalho sem rodar modelo — raster de 1 m JÁ PRONTO**
- Meta v1 no AWS Open Data: https://registry.opendata.aws/dataforgood-fb-forests/
  (COG a 1 m, `aws s3 --no-sign-request`, sem conta; também no GEE, licença
  CC BY 4.0). Melhor opção se quer o mapa direto; aceite a saturação >30 m.
- CHMv2 global pronto no bucket `dataforgood-fb-forestsv2`.

## 2) MELHOR dataset de altura MEDIDA (LiDAR) para validar — Brasil

**Sustainable Landscapes Brazil — LiDAR aéreo Embrapa/USFS/NASA CMS (ORNL DAAC)**
- Guia: https://daac.ornl.gov/CMS/guides/LiDAR_Forest_Inventory_Brazil.html
- WebGIS: https://www.paisagenslidar.cnptia.embrapa.br/
- DOI correto: **10.3334/ORNLDAAC/1644** (dos-Santos, Keller & Morton, 2019).
  ⚠️ o DOI …/1648 que às vezes aparece é OUTRO dataset — não usar.
- Nuvem ~10 pts/m² em tiles de 1 km² → CHM submétrico (~1 m). É o **padrão-ouro**
  (medida direta) usado para validar GEDI/ETH/Meta no Brasil.
- ✅ Tem faixas de voo em **Santa Catarina** (além de BA/SP) — referência
  brasileira mais próxima de Floripa.
- ⚠️ Cobertura ESPARSA (só faixas sobre sítios de pesquisa, não wall-to-wall).
  **Conferir no WebGIS se há tile sobre a ilha ANTES de contar com ponto-a-ponto.**
- Entrega LAZ cru (login Earthdata grátis); rasteriza-se o CHM com `lidR` (R) ou
  PDAL. Domínio público.

Alternativas de dataset medido:
- **PMSP LiDAR São Paulo** — https://registry.opendata.aws/pmsp-lidar/ —
  submétrico (19,5 pts/m²), excelente, mas só o município de SP.
- **EBA-INPE** (https://zenodo.org/records/7636454) — ótimo, mas transectos
  esparsos e só na Amazônia; não cobre Floripa.
- **Open-Canopy** (https://github.com/fajwel/Open-Canopy) — benchmark 1,5 m com
  LiDAR, mas 100% França + imagem SPOT paga; bom como método, não para aplicar
  direto na Mata Atlântica sem re-treino.

## 3) Caminho prático — gerar + validar em Floripa
1. **Gerar (≤2 m):** rodar CHMv2 sobre imagem óptica de alta resolução da ilha,
   OU baixar o tile pronto do bucket `dataforgood-fb-forestsv2` (v2) / AWS v1.
   Recortar na AOI.
2. **Verdade-terreno:** no WebGIS da Embrapa, ver se há transecto LiDAR sobre a
   ilha ou perto em SC. Se houver, baixar LAZ e rasterizar CHM de 1 m (lidR/PDAL).
3. **Validar:** reamostrar modelo e CHM-LiDAR para a mesma grade (ex. 10 m, reduz
   ruído de co-registro), parear pixel a pixel, calcular **RMSE + MAE + viés**.
   Olhar a dispersão nas alturas altas (onde satura).
4. **Sem LiDAR sobre a ilha:** validar contra a faixa de SC mais próxima
   (erro regional) e tratar as alturas como triagem, não medida absoluta;
   ancorar verticalmente com pontos GEDI se precisar.

**RMSE realista na Mata Atlântica densa: ~4 a 6 m**, com subestimação
sistemática do dossel alto (>30 m) mesmo na CHMv2. Calibrar (offset/regressão)
contra o LiDAR local antes de reportar números absolutos.

## Resumo de decisão
- Quer rápido, sem GPU, sem treinar → **baixar o raster Meta 1 m pronto (AWS/GEE)**.
- Quer o melhor modelo e topo de copa mais correto → **CHMv2 (DINOv3)**.
- Validação no Brasil → **Sustainable Landscapes Brazil (Embrapa/ORNL), DOI …/1644**,
  conferindo cobertura em SC no WebGIS.
