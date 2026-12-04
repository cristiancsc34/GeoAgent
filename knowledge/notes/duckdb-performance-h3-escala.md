# DuckDB — performance em datasets grandes e agregação com grid H3
Fonte: Qiusheng Wu, *Spatial Data Management with DuckDB* (2025), p. 120, 340-355, 404-405

[ ] não validado — testar rodando

## O que faz
Duas técnicas complementares para lidar com volumes grandes de detecções (milhões de polígonos/pontos): (1) práticas de performance no próprio DuckDB — filtrar cedo, usar amostragem, selecionar só colunas necessárias — que aproveitam o formato colunar do Parquet para ler só o que é preciso do disco/rede; (2) agregação espacial em grid hexagonal H3 (extensão community, não oficial), que resume um dataset gigante em células de tamanho fixo para permitir visualização/análise em escala regional ou global sem processar cada geometria individual toda vez.

## Passos

### Performance geral
1. Filtrar o quanto antes, no `WHERE`, antes de qualquer `JOIN`/agregação — o otimizador do DuckDB usa estatísticas de row group do Parquet para pular blocos inteiros de dado sem ler.
2. Selecionar só as colunas necessárias (`SELECT col1, col2` em vez de `SELECT *`) — em formato colunar isso reduz proporcionalmente o I/O.
3. Usar amostragem para prototipar consultas antes de rodar no dataset completo: `FROM tabela USING SAMPLE 1%` (ou 10%, 0.1% conforme a necessidade de confiança estatística). Bom para testar lógica de query antes de rodar em milhões de registros.
4. Usar `LIMIT` para inspecionar estrutura/schema rapidamente sem ler o dataset inteiro.
5. Persistir como Parquet particionado (por data, região, tile) quando o mesmo dataset for consultado repetidamente com filtro recorrente numa coluna.

### Agregação em grid H3
1. Instalar a extensão H3 (repositório community, não oficial): `INSTALL h3 FROM community; LOAD h3;` — além de `spatial` e `httpfs` se os dados vierem de nuvem.
2. Escolher a resolução do hexágono conforme a escala da análise (H3 tem 16 níveis, 0=mais grosseiro a 15=mais fino):
   - resolução 4 (~1.770 km² por célula): padrão regional/estadual/global.
   - resolução 6 (~36 km²): escala de cidade.
   - resolução 8 (~0,74 km²): escala de bairro/quadra.
   Detecções de construção/desmatamento provavelmente usam resolução mais fina (7-9) para análise municipal e mais grosseira (4-5) para visão nacional/estadual.
3. Converter cada geometria (ou seu centroide) em célula H3: `h3_latlng_to_cell(lat, lon, resolucao)`.
4. Agregar por célula: `GROUP BY h3_cell` contando ocorrências (`COUNT(*)`) ou somando área/outra métrica.
5. Gerar geometria do hexágono para visualização a partir do ID da célula: `ST_GeomFromText(h3_cell_to_boundary_wkt(h3_cell))`.
6. Persistir o resultado agregado em Parquet para reuso — evita reprocessar o dataset bruto a cada vez que se precisa visualizar.

## Pontos de atenção
- H3 dá células de área quase constante em qualquer latitude (diferente de grid lat/lon, que distorce perto dos polos) — importante para comparar densidade de detecções entre regiões do Brasil em latitudes diferentes.
- H3 é extensão "community", instalação usa sintaxe própria (`FROM community`), pode não estar disponível em builds mais restritos do DuckDB (ex.: DuckDB-Wasm) — testar disponibilidade no ambiente-alvo antes de depender dela em produção.
- Amostragem é aleatória e não garante reprodutibilidade entre execuções nem captura eventos raros — usar só para exploração/prototipagem, nunca para números finais de área desmatada/detecções confirmadas.
- Ganho de performance do "filtro cedo" é maior quando o filtro recai sobre a coluna de particionamento do Parquet (ex.: data, tile) — vale desenhar o esquema de particionamento dos exports do GEE pensando em quais filtros serão mais comuns depois (por data de detecção, por município, por nível de confiança).
