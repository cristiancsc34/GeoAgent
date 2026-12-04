# Mapa de conceito — equivalência GEE JavaScript (Code Editor) ↔ fontes Python do acervo

Dois dos três livros de referência (*Introduction to GIS Programming* cap.23, *GeoAI with Python* cap.16.14) ensinam Earth Engine via Python
(`ee` + `geemap`), não via Code Editor JavaScript — onde muita gente começa. A API
por trás é a mesma; só a sintaxe muda. Esta tabela evita reaprender o conceito ao trocar de
sintaxe.

| Conceito Earth Engine | JavaScript (Code Editor) | Python (`ee`/`geemap` — o que os livros ensinam) | Nota sintética |
|---|---|---|---|
| Autenticação/inicialização | implícita ao abrir code.earthengine.google.com, projeto escolhido na UI | `ee.Authenticate()` + `ee.Initialize(project="seu-projeto")` | gispro-geemap-earth-engine-basico.md |
| Carregar coleção | `ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')` | `ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")` | gispro-geemap-earth-engine-basico.md |
| Filtro espacial/temporal | `.filterBounds(geom).filterDate(a, b)` | `.filterBounds(geom).filterDate(a, b)` (idêntico) | gispro-geemap-earth-engine-basico.md |
| Composição sem nuvem | `.median()` sobre coleção mascarada | `.median()` (idêntico) | — (sem nota ainda) |
| Índice espectral | `.normalizedDifference(['B8','B4']).rename('NDVI')` | mesma chamada, objeto Python | gispro-ndvi-band-math-rioxarray.md (variante local com Rioxarray) |
| Extração de valor por região | `.reduceRegion({reducer, geometry, scale})` | `geemap.zonal_stats(...)` / `extract_values_to_points(...)` — funções de conveniência que chamam `reduceRegion` por baixo | gispro-earth-engine-reduceregion-zonal-stats.md |
| Amostragem p/ treino | `image.sampleRegions({collection, properties, scale})` | equivalente via `ee` direto (geemap não abstrai isso) | — (sem nota ainda) |
| Classificador | `ee.Classifier.smileRandomForest(n).train(...)` | mesma chamada, objeto Python | — (sem nota ainda) |
| Visualização interativa | `Map.addLayer(img, visParams, nome)` | `m = geemap.Map(); m.add_layer(img, visParams, nome)` | gispro-geemap-earth-engine-basico.md |
| Inspeção de pixel | clique com Inspector (painel lateral) | inspector tool do `geemap.Map` (mesmo painel, embutido no notebook) | gispro-geemap-earth-engine-basico.md |
| Exportação | `Export.image.toDrive({...})` (assíncrono, aba Tasks) | `geemap.ee_export_image(...)` / `download_ee_image(...)` | ../indexes/gispro-index.md seção 23.12 |
| Timelapse | `ee.Image.getVideoThumbURL` / `ui.Thumbnail` | `geemap.landsat_timelapse(...)` (mascaramento de nuvem embutido, não configurável em detalhe) | gispro-timelapse-change-detection.md |
| Satellite embeddings (AlphaEarth) | `ee.ImageCollection('GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL')` — **idêntico**, é só trocar sintaxe de objeto | mesma coleção, via `ee`/`geoai` | geoai-embeddings-gee-alphaearth.md |

## O que NÃO é portável para JS

- Todo o **deep learning** de *GeoAI with Python* (PyTorch, ResNet, U-Net, Mask R-CNN, ChangeStar,
  OmniCloudMask, SAM) roda fora do Earth Engine inteiramente — é Python puro com GPU local/Colab,
  sem equivalente no Code Editor. Migrar para essa camada significa usar um ambiente
  separado (não GEE), com os polígonos/rasters exportados do GEE como entrada.
- **DuckDB** (*Spatial Data Management with DuckDB*) também roda fora do GEE — é uma camada de pós-processamento sobre
  dados já exportados, não uma alternativa ao Code Editor.
- Funções de conveniência do `geemap` sem equivalente 1:1 em JS (ex.: `zonal_stats`,
  `landsat_timelapse`) precisam ser remontadas manualmente em JS a partir das funções
  primitivas da API (`reduceRegion`, `ui.Thumbnail`) — a lógica é replicável, a função pronta não.
