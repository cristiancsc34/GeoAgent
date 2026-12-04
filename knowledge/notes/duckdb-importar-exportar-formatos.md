# DuckDB — importar/exportar Shapefile, GeoJSON, CSV e Parquet
Fonte: Qiusheng Wu, *Spatial Data Management with DuckDB* (2025), p. 97-156

[ ] não validado — testar rodando

## O que faz
DuckDB, com a extensão spatial carregada, funciona como um "hub" universal de conversão de formatos geoespaciais: consegue ler (via `ST_Read`, que usa GDAL por baixo) e escrever (via `COPY ... TO`) praticamente todos os formatos comuns — Shapefile, GeoJSON, GeoPackage, Parquet/GeoParquet, CSV com coordenadas, JSON — usando a mesma sintaxe SQL, sem precisar de ferramenta externa (ogr2ogr, etc.) para conversões simples. Isso é útil num pipeline de sensoriamento remoto: os exports do GEE (normalmente Shapefile ou GeoJSON de polígonos de detecção) podem ser convertidos direto para GeoParquet dentro do DuckDB para consulta/armazenamento em escala.

## Passos
1. Instalar/carregar a extensão spatial (uma vez por conexão): `INSTALL spatial; LOAD spatial;`.
2. Importar um Shapefile ou GeoJSON (ou qualquer formato suportado por GDAL) usando `ST_Read`:
   `CREATE TABLE deteccoes AS SELECT * FROM ST_Read('caminho/arquivo.shp')`
   Para ver quais drivers/formatos estão disponíveis na instalação: `SELECT * FROM ST_Drivers()`.
3. Importar CSV com colunas de latitude/longitude (não é geometria "de verdade" até converter):
   `SELECT *, ST_Point(longitude, latitude) AS geom FROM read_csv_auto('arquivo.csv')`
4. Importar Parquet/GeoParquet direto (sem função especial, só referenciar o arquivo):
   `SELECT * FROM 'arquivo.parquet'` ou `read_parquet('arquivo.parquet')`.
5. Exportar uma tabela para Parquet (mais compacto e rápido para reuso):
   `COPY deteccoes TO 'deteccoes.parquet'`
6. Exportar filtrando/transformando em uma única instrução (streaming, sem tabela intermediária):
   `COPY (SELECT * FROM deteccoes WHERE confianca > 0.8) TO 'deteccoes_alta_confianca.parquet'`
7. Exportar para GeoJSON (para visualizar em mapas web / QGIS / Leaflet) via GDAL:
   `COPY deteccoes TO 'deteccoes.geojson' WITH (FORMAT GDAL, DRIVER 'GeoJSON')` (exige que a coluna de geometria seja do tipo GEOMETRY nativo, não WKB cru).
8. Exportar para Shapefile ou GeoPackage do mesmo jeito, trocando o `DRIVER` (`'ESRI Shapefile'`, `'GPKG'`). GeoPackage é preferível a Shapefile para dados novos (um único arquivo, tipos melhor suportados, sem limite de 2GB/10 caracteres de nome de coluna do .dbf).

## Pontos de atenção
- Shapefile tem limitações estruturais: nomes de coluna truncados em 10 caracteres, tipos de dado fracos (datas/precisão numérica), e é multi-arquivo (.shp/.dbf/.shx/.prj) — bom para compatibilidade, ruim como formato de armazenamento definitivo. O livro recomenda migrar para GeoPackage ou GeoParquet depois da importação inicial.
- Exportar para GeoJSON exige geometria no tipo nativo do DuckDB (`GEOMETRY`), não bytes WKB — se vier de um Parquet com WKB, converter antes com `ST_GeomFromWKB`.
- CSV com lat/lon não é espacial por si só — precisa do `ST_Point()` (ou equivalente) para virar geometria utilizável em funções `ST_*`.
- Para datasets grandes, exportar em Parquet particionado por uma coluna relevante (ex.: data de detecção, município) usando `COPY tabela TO 'pasta/' (FORMAT PARQUET, PARTITION_BY (coluna))` melhora desempenho de consultas futuras que filtram por essa coluna.
