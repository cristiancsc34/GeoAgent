# Catálogo de ferramentas e APIs — tudo mencionado nos 3 livros de referência

Guia para leigo: toda ferramenta/plataforma que aparece em *Introduction to GIS Programming*, *Spatial Data Management with DuckDB* e
*GeoAI with Python* (os três de Qiusheng Wu), o que ela faz, e se dá pra automatizar. Verificado via busca na web em 2026-07-13
(não é só o que os livros diziam em 2025/2026 — conferi se ainda é válido hoje).

## Antes de tudo: 2 tipos de "API" que você vai ver aqui

Isso confunde muita gente que está começando, então vale esclarecer:

1. **API web (serviço de terceiro)** — você manda uma requisição pela internet (com uma chave de
   acesso) e o processamento roda no servidor de outra empresa. Você não instala nada pesado,
   só paga (às vezes tem cota grátis) pelo uso. Ex.: Google Earth Engine, Moondream Cloud.
2. **Biblioteca/SDK (você roda na sua máquina)** — você instala com `pip install algo` e chama
   de dentro de um script Python. Isso **também é automatizável 100%** (é código, roda sozinho,
   sem clicar em nada) — só que quem paga o processamento é o seu computador, não um servidor de
   terceiro. A maioria das ferramentas dos 3 livros é desse tipo.

Ambos os tipos permitem automação completa (rodar sem você estar na frente da tela). A diferença
é só **onde** o processamento acontece e **quem** cobra por ele.

---

## 1. Núcleo do projeto — Google Earth Engine

| Ferramenta | O que faz | Automação | Esforço | Prioridade |
|---|---|---|---|---|
| **Google Earth Engine** | Catálogo de imagens de satélite do mundo inteiro + processamento pesado na nuvem do Google (é o que muita gente usa no Code Editor). | **API web (REST) + SDK Python + cliente JS**. O Code Editor é só uma interface visual em cima da mesma API — dá pra rodar tudo sem abrir navegador nenhum, via conta de serviço (service account). | Baixo pra continuar no Code Editor manual. Médio pra migrar pra automação real (exige criar credencial de conta de serviço no Google Cloud). | **Máxima — é a base do toolkit.** |

## 2. Manipulação de dados geoespaciais em Python (bibliotecas, sem servidor de terceiro)

Todas do *Introduction to GIS Programming*. Nenhuma tem "API web" — são pacotes que você instala e chama em script.
Isso não é limitação: 100% automatizável, só roda no seu computador/servidor, não na nuvem de
outra empresa.

| Ferramenta | O que faz | Automação | Esforço | Fonte |
|---|---|---|---|---|
| **GeoPandas** | Tabelas com geometria (pontos/linhas/polígonos) — o "Excel" dos dados vetoriais. | Biblioteca Python (`pip install geopandas`). | Baixo | *Introduction to GIS Programming* cap.16 |
| **Rasterio** | Ler/escrever/recortar imagens raster (GeoTIFF) banda a banda. | Biblioteca Python. | Baixo | *Introduction to GIS Programming* cap.17 |
| **Xarray** | Dados multidimensionais com rótulo (tempo, banda, x, y) — bom pra série temporal de satélite. | Biblioteca Python. | Médio | *Introduction to GIS Programming* cap.18 |
| **Rioxarray** | Xarray + informação geoespacial (CRS, transform) — cálculo de NDVI local, fora do GEE. | Biblioteca Python. | Baixo-médio | *Introduction to GIS Programming* cap.19 |
| **GDAL/OGR** | "Motor" por trás de quase tudo acima — converte formato, reprojeta, recorta, via linha de comando ou Python. | **CLI + biblioteca Python.** Ótimo pra automação em lote (script bash chamando `gdal_translate`, `ogr2ogr`). | Baixo | *Introduction to GIS Programming* cap.26 |
| **WhiteboxTools** | +500 ferramentas de geoprocessamento (hidrologia, LiDAR, terreno) que não existem prontas no GEE. | Biblioteca Python + CLI. | Médio | *Introduction to GIS Programming* cap.21 |

## 3. Visualização / mapas interativos

| Ferramenta | O que faz | Automação | Esforço | Fonte |
|---|---|---|---|---|
| **Leafmap** | Mapas interativos em notebook Python (Leaflet por baixo), inclusive ligado direto ao Earth Engine. Criado pelo mesmo autor dos 3 livros. | Biblioteca Python. Gera HTML que dá pra publicar automaticamente. | Baixo | *Introduction to GIS Programming* cap.20 / *GeoAI with Python* cap.5 |
| **MapLibre** | Mapas 3D no navegador (sucessor open-source do Mapbox GL). | Biblioteca JS/Python. | Médio | *Introduction to GIS Programming* cap.22 |
| **HyperCoast** | Visualizar dados hiperespectrais de satélite (AVIRIS, PACE, EMIT) em ambiente costeiro. Nicho — só relevante se um dia usar sensor hiperespectral. | `pip install hypercoast` (confirmado no PyPI, mantido pela mesma equipe opengeos). | Médio | *Introduction to GIS Programming* cap.24 |

## 4. Armazenamento e consulta em escala (fora do GEE)

| Ferramenta | O que faz | Automação | Esforço | Fonte |
|---|---|---|---|---|
| **DuckDB** | Banco de dados analítico que roda embutido (sem servidor) — lê GeoParquet/CSV/Shapefile direto, faz join espacial, agrega milhões de linhas rápido. | **CLI + biblioteca Python/Node/etc.** Sem servidor pra manter — ideal pra automação simples (um script chama e pronto). | Baixo | *Spatial Data Management with DuckDB* (livro inteiro) |
| **DBeaver** | Interface gráfica (GUI) pra explorar bancos de dados, incluindo DuckDB. | App desktop — não é feito pra automação, é pra você olhar os dados manualmente. | — (não automatizável, nem precisa) | *Spatial Data Management with DuckDB* cap.1 |
| **Apache Sedona** | Como o DuckDB, mas distribuído em cluster (Apache Spark) — só compensa se o volume passar de dezenas de milhões de registros/vários TB. | Biblioteca Python (`pip install "apache-sedona[spark]"`), exige Spark configurado (mais complexo de montar). | Alto (não vale a pena agora) | *Introduction to GIS Programming* cap.28 |
| **Extensão H3 (dentro do DuckDB)** | Agrega pontos/polígonos em grade hexagonal — útil pra visualizar densidade de detecções em escala nacional. | Vem junto com DuckDB (`INSTALL h3 FROM community`). | Baixo | *Spatial Data Management with DuckDB* cap.12 |

## 5. Fontes de dados de satélite (catálogos, não "apps")

| Fonte | O que é | Automação | Esforço | Fonte |
|---|---|---|---|---|
| **STAC (SpatioTemporal Asset Catalog)** | Um *padrão* de API pra catálogos de imagem de satélite — não é uma empresa, é um formato que várias usam (Planetary Computer, AWS, USGS). | **API web (REST) + biblioteca `pystac-client`.** Já nasceu pra automação. | Baixo | *GeoAI with Python* cap.4 |
| **Microsoft Planetary Computer** | Catálogo gratuito de imagens (Sentinel, Landsat, NAIP e dezenas de outras) hospedado pela Microsoft, com processamento na nuvem deles. | API web STAC + SDK Python (`planetary-computer`). Precisa de uma chave gratuita. | Baixo | *GeoAI with Python* cap.4 |
| **Overture Maps** (building footprints globais) | Dados abertos de edificações, estradas, uso do solo do mundo inteiro, mantido por consórcio (Amazon, Meta, Microsoft, TomTom). | **Sem API tradicional — acesso direto a bucket S3/Azure em GeoParquet.** Automatizável via DuckDB, `pip install overturemaps` (CLI oficial), ou GDAL. Confirmado: dá pra consultar só a região que interessa sem baixar o mundo todo. | Baixo | *Spatial Data Management with DuckDB* cap.12 |
| **AlphaEarth / Satellite Embedding** | Embeddings anuais globais do Google (10m, 2017-2024) — resume o "estado" de cada pixel num vetor, sem precisar baixar imagem bruta. | **Já é Earth Engine** (`GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`) — mesma API do item 1, ou como GeoTIFF direto num bucket público do Google Cloud (`gs://alphaearth_foundations`) se preferir não usar o GEE. | Baixo | *GeoAI with Python* cap.16 |

## 6. IA / Deep Learning para sensoriamento remoto

Esta categoria é a mais "nova"/menos estável — confirmei cada uma na web porque muda rápido.

| Ferramenta | O que faz | Automação | Esforço | Fonte |
|---|---|---|---|---|
| **geoai-py** (pacote do próprio livro *GeoAI with Python*) | Empacota classificação, detecção, segmentação, change detection num framework único (PyTorch por baixo). Confirmado ativo: `pip install geoai-py`, mantido no GitHub `opengeos/geoai`, artigo publicado no JOSS. | Biblioteca Python. Exige GPU pra treinar (CPU funciona, mas lento) — inferência com modelo já treinado roda em CPU numa boa. | Médio-alto | *GeoAI with Python* (livro inteiro) |
| **PyTorch + torchgeo** | Motor de deep learning + extensão pra dados geoespaciais (datasets prontos, transformações que respeitam CRS). | Biblioteca Python. | Alto (curva de aprendizado real) | *GeoAI with Python* cap.2, 16.12 |
| **segment-geospatial (samgeo)** | Aplica o Segment Anything Model (SAM/SAM2/SAM3) em imagem de satélite — segmenta objetos "apontando" ou por caixa, sem treinar nada. Confirmado ativo, do mesmo autor dos livros (`opengeos/segment-geospatial`), instala com `pip install segment-geospatial`. | Biblioteca Python. Também tem **plugin GUI pronto pro QGIS** (não exige código nenhum). | Baixo-médio (é a porta de entrada mais fácil pra deep learning) | *GeoAI with Python* cap.14 |
| **OmniCloudMask** | Detecta nuvem/sombra por deep learning (alternativa ao QA60 do GEE). Confirmado ativo no PyPI (`pip install omnicloudmask`), atualizado em mar/2026, valida em Sentinel-2/Landsat/PlanetScope/Maxar. | Biblioteca Python. | Baixo (função pronta, só chamar) | *GeoAI with Python* cap.9.7 |
| **ChangeStar / Changen2** | Detecção de mudança + segmentação de edificação simultânea via rede siamesa, com pesos pré-treinados. | Biblioteca Python (parte do ecossistema `geoai-py`/torchgeo), exige baixar pesos do modelo. | Alto | *GeoAI with Python* cap.12 |
| **Moondream** (Vision-Language Model) | Você "conversa" com a imagem em linguagem natural — pergunta "tem construção nova aqui?" e ele responde, sem treinar classificador nenhum. | **Tem os dois:** roda local (biblioteca Python, mais barato mas precisa de máquina razoável) OU **API web paga** (Moondream Cloud, confirmado: US$0,30/milhão de tokens de entrada, US$2,50/milhão de saída, plano grátis com 5.000 requisições/dia e US$5/mês de crédito). | Baixo — é a forma mais rápida de "testar uma ideia" sem infraestrutura. | *GeoAI with Python* cap.15, 20 |
| **Clay** (foundation model) | Outro modelo de embeddings de satélite, similar ao AlphaEarth/TESSERA, open-source. | Biblioteca Python (menos documentado que os outros dois na busca — vale conferir o repositório oficial antes de investir tempo). | Médio | *GeoAI with Python* cap.16 |
| **TESSERA** (via pacote `geotessera`) | Embeddings anuais globais (10m, Sentinel-1+2 combinados), open-source, licença CC0 (uso livre, comercial inclusive). Confirmado ativo: `pip install geotessera`, mantido pela Universidade de Cambridge. | Biblioteca Python. | Médio | *GeoAI with Python* cap.16.13 |

## 7. Dashboards / publicar resultado como app

| Ferramenta | O que faz | Automação | Esforço | Fonte |
|---|---|---|---|---|
| **Voilà** | Transforma um notebook Jupyter num app web simples (sem precisar aprender front-end). | Biblioteca Python — o "app" resultante é servido automaticamente, sem manutenção manual. | Baixo | *Introduction to GIS Programming* cap.27 |
| **Solara** | Como o Voilà, mas mais robusto pra app maior/mais interativo. | Biblioteca Python. | Médio | *Introduction to GIS Programming* cap.27 |
| **QGIS + plugin GeoAI** | QGIS é o "Excel" do GIS (gratuito, desktop). O plugin GeoAI (do mesmo autor) traz segmentação, detecção, VLM direto na interface, sem programar. | App desktop, mas o QGIS tem `qgis_process` (CLI) e PyQGIS (API Python) pra automação headless se precisar depois. | Baixo pra usar manual; médio pra automatizar | *GeoAI with Python* cap.17-23 |

## 8. Infraestrutura de apoio (não é o pipeline em si, mas viabiliza automação de verdade)

| Ferramenta | O que faz | Automação | Fonte |
|---|---|---|---|
| **GitHub** | Guarda o código com histórico + **GitHub Actions**: roda scripts automaticamente em horário fixo ou quando algo muda (ex.: rodar um script de desmatamento toda semana sozinho). | **API REST + GraphQL completas**, é a peça-chave pra transformar isso tudo em pipeline automático de verdade. | *Introduction to GIS Programming* cap.4 |
| **Docker** | Empacota o ambiente (Python + bibliotecas certas) pra rodar igual em qualquer máquina/servidor. | CLI + API. | *Introduction to GIS Programming* cap.7 |
| **Conda / uv** | Gerenciador de pacotes/ambiente Python — evita "na minha máquina funciona". | CLI. | *Introduction to GIS Programming* cap.2 |
| **Google Colab** | Notebook Python gratuito na nuvem do Google, com GPU grátis limitada — bom pra testar deep learning sem comprar placa de vídeo. | Parcialmente automatizável (tem API limitada via Google Drive); não é feito pra rodar sem supervisão. | *Introduction to GIS Programming* cap.5 |
| **JupyterLab** | Notebook local. Tem servidor com API REST própria (`Jupyter Server API`) que permite rodar notebook automaticamente (ex.: com a ferramenta `papermill`). | API web local + CLI. | *Introduction to GIS Programming* cap.6 |

---

## Por onde começar

1. **Earth Engine como API principal** — com a chave da conta de serviço em `.secrets/ee-key.json`
   (ou em `EE_KEY_PATH`), `geo_claude_toolkit.gee_helpers.conectar()` já basta para rodar scripts sem
   navegador. Onde cadastrar cada API: [como-obter-acesso-apis.md](como-obter-acesso-apis.md).
2. **Se quiser o primeiro salto real de automação sem aprender deep learning**: GitHub Actions
   rodando um script Python com a API do Earth Engine (via conta de serviço) em horário fixo —
   isso sozinho já automatiza "rodar toda semana e me avisar se algo mudou".
3. **Se quiser testar IA "conversando com a imagem" sem infraestrutura**: Moondream Cloud (API
   paga, mas com plano grátis generoso) é o menor esforço de todo o catálogo pra prototipar
   "será que dá pra perguntar pra imagem se tem construção nova aqui".
4. **segment-geospatial (SAM)** é a porta de entrada mais fácil pra deep learning de verdade —
   tem plugin gráfico no QGIS, não exige treinar nada, só "apontar" no objeto.
5. **DuckDB** só entra quando já existir volume de detecções pra armazenar/consultar — não é
   bloqueante agora.
6. **Apache Sedona** e treinar modelo próprio (ChangeStar, torchgeo do zero) são os itens de
   maior esforço do catálogo — deixar pra quando os passos mais simples já tiverem sido testados
   e mostrarem necessidade real de mais poder de processamento.

---

Sources:
- [segment-geospatial - SamGeo](https://pypi.org/project/segment-geospatial/)
- [GitHub - opengeos/segment-geospatial](https://github.com/opengeos/segment-geospatial)
- [GeoAI with Python](https://book.opengeoai.org/)
- [Announcing Moondream Cloud](https://moondream.ai/blog/announcing-moondream-cloud)
- [Moondream Pricing](https://moondream.ai/pricing)
- [Moondream Cloud pricing docs](https://docs.moondream.ai/pricing/)
- [omnicloudmask · PyPI](https://pypi.org/project/omnicloudmask/)
- [GitHub - DPIRD-DMA/OmniCloudMask](https://github.com/DPIRD-DMA/OmniCloudMask)
- [geotessera · PyPI](https://pypi.org/project/geotessera/)
- [GitHub - ucam-eo/tessera](https://github.com/ucam-eo/tessera)
- [TESSERA — A pixel-wise earth observation foundation model](https://geotessera.org/)
- [Overture Documentation — Getting data](https://docs.overturemaps.org/getting-data/)
- [Overture Documentation — DuckDB](https://docs.overturemaps.org/getting-data/duckdb/)
- [overturemaps · PyPI](https://pypi.org/project/overturemaps/)
- [Apache Sedona — Install Sedona Python](https://sedona.apache.org/latest-snapshot/setup/install-python/)
- [apache-sedona · PyPI](https://pypi.org/project/apache-sedona/)
- [Introduction to the Satellite Embedding Dataset — Google Earth Engine](https://developers.google.com/earth-engine/tutorials/community/satellite-embedding-01-introduction)
- [Satellite Embedding V1 — Earth Engine Data Catalog](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL)
- [AlphaEarth Foundations — Google DeepMind](https://deepmind.google/blog/alphaearth-foundations-helps-map-our-planet-in-unprecedented-detail/)
- [AlphaEarth Foundations Satellite Embeddings on Google Cloud Storage](https://medium.com/google-earth/alphaearth-foundations-satellite-embeddings-now-available-on-google-cloud-storage-f9ab0f7252d6)
- [geoai-py · PyPI](https://pypi.org/project/geoai-py/)
- [GitHub - opengeos/geoai](https://github.com/opengeos/geoai)
- [HyperCoast · PyPI](https://pypi.org/project/HyperCoast/0.6.2/)
- [GitHub - opengeos/HyperCoast](https://github.com/opengeos/HyperCoast)
