# Base de conhecimento

Notas de procedimento em português, escritas com palavras próprias. Ordem de
consulta (a mesma que a skill `pesquisa-profunda` segue):

1. Este índice.
2. A nota do tema em `notes/` — resolve na maioria dos casos.
3. O índice do livro em `indexes/` — diz em que página do livro está o assunto.
   Os livros **não** estão neste repositório (direito autoral).

Legenda de status: **validado** = rodado de verdade, com data e resultado na nota;
**verificado** (marcador `[x] fontes verificadas`) = fontes conferidas por verificação adversarial, sem rodar tudo;
**não validado** = procedimento descrito, ainda não testado. Use como ponto de partida.

## Notas (`notes/`)

### Limites e área
| Nota | Status |
|---|---|
| [Limites administrativos: OSM vs IBGE oficial (e a armadilha do nome)](notes/limites-oficiais-ibge-osm.md) | validado |

### Detecção de mudança e validação
| Nota | Status |
|---|---|
| [Como validar detecção de mudança — fontes de erro e formas de conferir](notes/validacao-deteccao-mudanca.md) | não validado (roteiro + checklist) |
| [Detecção de mudança: métodos clássicos e deep learning](notes/geoai-deteccao-mudanca.md) | não validado |
| [Satellite embeddings + Random Forest + AlphaEarth no Earth Engine](notes/geoai-embeddings-gee-alphaearth.md) | não validado |
| [Timelapse no Earth Engine — detecção visual de mudança](notes/gispro-timelapse-change-detection.md) | não validado |
| [Datasets brasileiros de referência: MapBiomas, PRODES e DETER](notes/brasil-mapbiomas-prodes-deter.md) | não validado |

### Altura de vegetação
| Nota | Status |
|---|---|
| [Altura de árvore/dossel por satélite — métodos e margem de erro](notes/altura-arvore-satelite.md) | verificado |
| [Altura de dossel em ≤2 m — repositório + dataset medido](notes/altura-2m-github-solucao.md) | verificado |

### Radar
| Nota | Status |
|---|---|
| [InSAR — medir deformação de terreno por radar](notes/insar-deformacao-terreno.md) | verificado; experimento de banda L não validado |

### Classificação, segmentação e acurácia
| Nota | Status |
|---|---|
| [Avaliação de acurácia: matriz de confusão, mAP e IoU](notes/geoai-avaliacao-acuracia.md) | não validado |
| [Classificação de imagem: do Random Forest ao deep learning](notes/geoai-classificacao-supervisionada.md) | não validado |
| [Segmentação semântica: edificações e uso do solo pixel a pixel](notes/geoai-segmentacao-semantica.md) | não validado |
| [Detecção de objetos: edificações/veículos individuais](notes/geoai-object-detection.md) | não validado |
| [Detecção de nuvem/sombra e máscara cloud-free](notes/geoai-cloud-masking.md) | não validado |

### Earth Engine em Python
| Nota | Status |
|---|---|
| [Geemap/Earth Engine — fluxo básico](notes/gispro-geemap-earth-engine-basico.md) | não validado |
| [Estatísticas zonais e extração de pixels (reduceRegion)](notes/gispro-earth-engine-reduceregion-zonal-stats.md) | não validado |
| [NDVI e band math com Rioxarray (fora do Earth Engine)](notes/gispro-ndvi-band-math-rioxarray.md) | não validado |

### DuckDB (SQL espacial)
| Nota | Status |
|---|---|
| [DuckDB + GeoParquet — leitura em nuvem sem download local](notes/duckdb-geoparquet-cloud.md) | não validado |
| [DuckDB — importar/exportar Shapefile, GeoJSON, CSV e Parquet](notes/duckdb-importar-exportar-formatos.md) | não validado |
| [DuckDB — join espacial entre detecções e polígonos de referência](notes/duckdb-join-espacial.md) | não validado |
| [DuckDB — performance em datasets grandes e grid H3](notes/duckdb-performance-h3-escala.md) | não validado |

## Outros materiais

- [Como obter acesso a cada API](como-obter-acesso-apis.md) — links de cadastro do Earth Engine e das demais APIs, e onde guardar a chave.
- [Catálogo de ferramentas e APIs](catalogo-ferramentas-apis.md) — o que cada ferramenta faz e se dá para automatizar.
- [Mapa de conceito: Earth Engine JavaScript ↔ Python](concept-maps/gee-js-vs-fontes-python.md)
- Índices dos livros: [GIS Programming](indexes/gispro-index.md) · [DuckDB](indexes/duckdb-index.md) · [GeoAI](indexes/geoai-index.md)

## Livros de referência (citados, não incluídos)

- Qiusheng Wu. *Introduction to GIS Programming*. 2025.
- Qiusheng Wu. *Spatial Data Management with DuckDB: From SQL Basics to Advanced Geospatial Analytics*. 2025.
- Qiusheng Wu. *GeoAI with Python: A Practical Guide to Open-Source Geospatial AI*. 2026.

As notas que citam esses livros são resumos com palavras próprias e indicam a
página. Os índices em `indexes/` reproduzem apenas títulos de capítulo e seção
com o número da página, como guia de leitura para quem tem o livro.
