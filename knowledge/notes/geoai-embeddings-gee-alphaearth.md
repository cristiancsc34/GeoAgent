# Satellite embeddings + Random Forest + AlphaEarth no Google Earth Engine

Fonte: Qiusheng Wu, *GeoAI with Python* (2026), p. 305-330

[ ] não validado — testar rodando

## O que faz
É o único trecho do livro que usa Google Earth Engine de forma direta e concreta (via API Python `ee`/`geemap`, não o Code Editor JavaScript, mas os conceitos e o dataset são replicáveis em JS). A ideia central: em vez de treinar uma rede neural do zero, usa-se um "embedding" (vetor numérico pré-calculado por um modelo de fundação) que já resume o conteúdo espectral/espacial/temporal de cada pixel ou tile, e sobre esse vetor treina-se um classificador leve (Random Forest, k-NN, regressão logística) ou compara-se embeddings de anos diferentes para detectar mudança — sem precisar baixar nem processar a imagem bruta.

## Passos

### Treinar Random Forest sobre embeddings (cap. 16.10)
1. Obter os vetores de embedding para os pontos de treino (cada ponto/pixel já vem representado por um vetor de N dimensões, não pela imagem bruta).
2. Treinar um classificador leve (k-NN, Random Forest ou regressão logística) usando esses vetores como features de entrada — o livro destaca que esse approach atinge boa acurácia com poucas amostras rotuladas, porque o trabalho pesado de extrair features relevantes já foi feito pelo modelo de fundação.
3. Esse é conceitualmente o approach mais rápido de adaptar num projeto GEE caso se queira testar RF sem escrever uma rede neural: usar embeddings prontos (AlphaEarth, no GEE) como entrada de um RF treinado com poucos pontos rotulados de construção irregular/desmatamento.

### AlphaEarth no Google Earth Engine (cap. 16.14) — o mais próximo de quem já usa o GEE
1. Autenticar e inicializar o Earth Engine (`ee.Authenticate()`, `ee.Initialize(project=...)`).
2. Carregar a coleção de embeddings anuais: `ee.ImageCollection("GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL")` — cobre de 2017 a 2024, cada pixel representando uma área de 10x10m, disponível globalmente direto no GEE (isso é replicável no Code Editor JavaScript, só trocando a sintaxe Python por JS).
3. Filtrar por data e por região de interesse (`filterDate`, `filterBounds`).
4. Visualizar os embeddings como composição RGB falsa-cor escolhendo 3 das bandas do vetor (o exemplo usa bandas A01, A16, A09) — serve como inspeção visual rápida, não como interpretação espectral tradicional (essas bandas não são reflectância).
5. Para detecção de mudança sem treinar nada: calcular o produto escalar (dot product) entre o embedding do ano 1 e o embedding do ano 2 pixel a pixel — como os vetores são normalizados, esse dot product funciona como similaridade de cosseno. Valores próximos de 1 = área estável; valores baixos = mudança significativa.
6. Tudo isso roda na nuvem do GEE, sem baixar raster nenhum — escala para qualquer região coberta pelo AlphaEarth.

## Pontos de atenção
- O código do livro é em Python (biblioteca `geoai` + `ee`), não JavaScript puro do Code Editor — mas o dataset (`GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`) e a lógica (ImageCollection, filterDate, filterBounds, multiply().reduce(ee.Reducer.sum())) são diretamente portáveis para o Code Editor GEE em JavaScript, já que a API Earth Engine é a mesma por trás dos dois clientes.
- Essa é possivelmente a técnica de menor esforço de implementação para prototipar detecção de mudança (construção nova, desmatamento) diretamente num projeto do Earth Engine: não exige treinar rede neural nem baixar imagem — só carregar a coleção de embeddings, filtrar a área/anos de interesse, e calcular a similaridade entre dois anos.
- Como é um approach de similaridade genérica (não treinado especificamente para "construção" ou "desmatamento"), ele aponta ONDE algo mudou, mas não classifica automaticamente O QUE mudou — para isso ainda seria necessário: (a) inspeção visual da área sinalizada, ou (b) treinar um classificador (RF, por exemplo) sobre os embeddings dos pontos já identificados como mudança, usando exemplos rotulados de "virou construção" vs "virou desmatamento" vs "outra mudança".
- O AlphaEarth é anual (uma imagem-resumo por ano), então não serve para monitoramento de curto prazo (ex. detectar uma construção erguida em poucas semanas) — para isso o pipeline de mudança tradicional com Sentinel-2 (image differencing/CVA, ver nota de change detection) ou o modelo ChangeStar continuam mais adequados.
- Vale testar esse fluxo de similaridade AlphaEarth como uma primeira triagem de larga escala (varrer grandes áreas rapidamente) antes de aplicar métodos mais pesados/precisos só nas áreas sinalizadas como mudança.
