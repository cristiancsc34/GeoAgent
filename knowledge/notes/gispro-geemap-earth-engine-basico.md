# Geemap/Earth Engine — fluxo básico (Python)
Fonte: Qiusheng Wu, *Introduction to GIS Programming* (2025), p. 359-374 (Cap. 23, seções 23.3-23.9)

[ ] não validado — testar rodando

## O que faz
Descreve como iniciar uma sessão do Earth Engine a partir de Python usando o pacote `geemap` (criado pelo mesmo autor do livro, Qiusheng Wu), incluindo autenticação, criação de mapas interativos, carregamento de datasets (Image/ImageCollection/FeatureCollection) e ferramentas de inspeção visual. É o equivalente em Python ao que se faz no GEE Code Editor com JavaScript — os conceitos da API (filterBounds, filterDate, filtros de nuvem, clip, estilos) são os mesmos, só muda a sintaxe.

## Passos
1. Instalar/importar: `import ee` e `import geemap` (no Colab já vem pré-instalado).
2. Autenticar uma vez por máquina/sessão: `ee.Authenticate()` — abre o navegador para login Google.
3. Inicializar a sessão apontando para o projeto do Google Cloud: `ee.Initialize(project="seu-projeto")` (o ID do seu projeto no Google Cloud; no toolkit ele vem de `EE_PROJECT`).
4. Criar um mapa interativo: `m = geemap.Map(center=[lat, lon], zoom=Z)`.
5. Carregar uma imagem ou coleção pelo ID do catálogo, por exemplo `ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")`.
6. Filtrar por área e data: encadear `.filterBounds(geometria)`, `.filterDate("YYYY-MM-DD", "YYYY-MM-DD")` e, se necessário, `.filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 5))`.
7. Reduzir a coleção filtrada a uma única imagem representativa, geralmente com `.median()`.
8. Adicionar a camada ao mapa com parâmetros de visualização (bandas RGB, min/max): `m.add_layer(imagem, vis_params, "nome_da_camada")`.
9. Usar ferramentas de inspeção — o inspetor de pixel (clique no mapa para consultar valores), o editor de camadas (ajustar paleta/min/max sem reescrever código) e a ferramenta de desenho (`m.user_roi` retorna a última geometria desenhada como `ee.Geometry`, útil para recortar/testar em uma área específica sem digitar coordenadas).

## Pontos de atenção
- O projeto do Google Cloud precisa ter a API do Earth Engine habilitada antes do primeiro uso (registro em code.earthengine.google.com/register).
- `ee.Authenticate()` só é necessário uma vez por ambiente; em sessões seguintes basta `ee.Initialize()`.
- O filtro de nuvem por porcentagem (`CLOUDY_PIXEL_PERCENTAGE`) é um atributo de metadado da cena inteira, não uma máscara de pixel — ele descarta cenas muito nubladas, mas não remove nuvens residuais dentro de uma cena aprovada (para isso é preciso mascaramento de pixel, não coberto em detalhe nesse trecho do livro).
- `m.user_roi` (desenho manual) é útil para prototipagem interativa em notebook, mas não se aplica diretamente ao Code Editor JS do GEE — lá o equivalente é desenhar geometria na ferramenta de import e referenciar a variável gerada.
