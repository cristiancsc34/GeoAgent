# DuckDB + GeoParquet — leitura em nuvem sem download local
Fonte: Qiusheng Wu, *Spatial Data Management with DuckDB* (2025), p. 108-121

[ ] não validado — testar rodando

## O que faz
GeoParquet é Parquet comum acrescido de metadados espaciais (CRS, tipo de geometria, bounding box). O DuckDB lê Parquet/GeoParquet direto de S3/HTTP (via extensão `httpfs`) sem baixar o arquivo inteiro: ele usa os metadados de cada "row group" para pular blocos que não interessam à consulta (filtro ou colunas não usadas), então mesmo arquivos de dezenas de GB respondem em segundos quando a query é seletiva. Isso é exatamente o padrão que interessa para armazenar/consultar polígonos de detecção (construção irregular, desmatamento) exportados do GEE em escala, sem precisar de um banco espacial "de verdade" rodando em servidor.

## Passos
1. Instalar e carregar as extensões necessárias uma vez por sessão/conexão:
   `INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;` (equivalente em Python: `con.install_extension("spatial")` / `con.load_extension(...)`, idem para httpfs).
2. Consultar um Parquet/GeoParquet local ou remoto sem "importar" antes — basta referenciar o caminho/URL direto num `FROM`:
   `SELECT * FROM 's3://bucket/caminho/arquivo.parquet' WHERE <filtro> LIMIT 10`
   ou com `read_parquet('caminho', hive_partitioning=true)` quando o dataset está particionado em pastas (ex: `ano=2026/mes=07/`).
3. Se o dataset estiver particionado em múltiplos arquivos, usar wildcard: `'s3://bucket/tema=x/*.parquet'` — o DuckDB trata como um dataset lógico único.
4. Geometrias em GeoParquet costumam vir como WKB (bytes). Se aparecerem como bytes "crus" em vez de geometria, converter explicitamente:
   `SELECT * EXCLUDE geometry, ST_GeomFromWKB(geometry) AS geometry FROM 'arquivo.parquet'`
5. Para persistir localmente uma versão já filtrada/convertida (recomendado para reuso): `CREATE TABLE t AS SELECT ... FROM 'origem.parquet'` e depois `COPY t TO 'saida.parquet'`.
6. Para exportar em partições (ex.: por município, por data de detecção): `COPY tabela TO 'pasta/' (FORMAT PARQUET, PARTITION_BY (coluna))` — cria subpastas estilo Hive (`coluna=valor/`).
7. Para acesso a bucket privado (S3), configurar credenciais via variáveis de ambiente (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`) antes de rodar a query, ou usar `CREATE SECRET` do DuckDB.

## Pontos de atenção
- `httpfs` precisa estar carregado ANTES de qualquer referência a caminho `s3://` ou `https://`, senão dá erro de "protocolo não suportado".
- A vantagem de custo/velocidade (ler só o necessário) só existe se a query tiver `WHERE`/`SELECT colunas específicas` — um `SELECT *` sem filtro em arquivo remoto ainda baixa tudo.
- Converter CSV/Shapefile para Parquet uma única vez e reutilizar é o padrão recomendado no livro quando o mesmo dataset é consultado repetidamente (evita reprocessar/reparsing a cada execução) — bom encaixe para os exports recorrentes do GEE.
- Geometria em GeoParquet só compensa converter para o tipo nativo (`ST_GeomFromWKB`) se for usar funções espaciais (`ST_Intersects`, `ST_Area` etc.) repetidamente; para só ler/repassar adiante, WKB cru já basta.
