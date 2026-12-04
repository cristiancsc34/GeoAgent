# Earth Engine — estatísticas zonais e extração de pixels (equivalente a reduceRegion)
Fonte: Qiusheng Wu, *Introduction to GIS Programming* (2025), p. 384-391, 399-418 (Cap. 23, seção 23.11 e 23.14)

[ ] não validado — testar rodando

## O que faz
Mostra como resumir valores de pixel de uma imagem (ou coleção) dentro de regiões geográficas — a operação central para transformar "raster cru" em números tabulares (média de NDVI por polígono, elevação por município, etc.). No geemap Python isso é encapsulado em funções de conveniência (`zonal_stats`, `image_stats_by_zone`, `extract_values_to_points`), mas por baixo elas chamam `reduceRegion`/`reduceRegions`, que é a mesma função disponível no GEE Code Editor em JavaScript.

## Passos
1. Ter uma imagem (ex.: `ee.Image("USGS/SRTMGL1_003")`) e uma coleção de feições/geometria de referência (ex.: `ee.FeatureCollection("TIGER/2018/States")` ou um polígono desenhado).
2. Para extrair valores em pontos: usar uma FeatureCollection de pontos e a função de extração, especificando a escala (resolução em metros) — ex. `scale=90` para SRTM de 90m. O resultado pode ser salvo direto em shapefile ou CSV.
3. Para extrair valores ao longo de uma linha (transecto): desenhar/definir uma `ee.Geometry.LineString`, escolher um redutor (`"mean"`), número de segmentos, e a função retorna um DataFrame pandas com distância x valor — útil para perfis (ex. perfil de elevação, mas o mesmo padrão serve para perfil de NDVI ao longo de uma borda de desmatamento).
4. Para estatística por zona/polígono (o mais usado em monitoramento): chamar a função de estatística zonal passando a imagem, a FeatureCollection de zonas, o tipo de estatística (`MEAN`, `STD` etc.) e a escala. O resultado é exportado para CSV.
5. Para estatística por categoria dentro de zonas (ex.: área de cada classe de uso do solo por município): usar a variante "by group/zone" que cruza uma imagem categórica (como land cover) com os polígonos e soma pixels por classe, exportando totais e percentuais.
6. Para análises mais customizadas (scatter plot entre bandas, correlação), usar diretamente `reduceRegion` com um redutor como `ee.Reducer.toList()` sobre uma geometria, pegando listas de valores por banda para depois plotar ou calcular estatísticas manualmente.

## Pontos de atenção
- A escala (parâmetro `scale`) importa muito: se for menor que a resolução nativa do dado, o processamento fica lento e não ganha precisão real; se for maior, perde detalhe. Sempre casar com a resolução do sensor (ex. 10m Sentinel-2, 30m Landsat).
- `reduceRegion` tem limite de pixels processados por padrão no GEE — para polígonos grandes ou escalas finas pode ser necessário aumentar `maxPixels` ou usar `bestEffort=True` (não detalhado neste trecho do livro, mas é comportamento conhecido da API Earth Engine e vale testar).
- No JS Code Editor a lógica é idêntica: mesma cadeia `.reduceRegion({reducer, geometry, scale})`, só muda a sintaxe de objeto/dicionário.
- Estatística por zona com imagem categórica (land cover) é diretamente aplicável para quantificar área de classes específicas (ex. "construído" vs "vegetação") dentro de um perímetro de análise — cenário central em monitoramento.
