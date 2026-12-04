# DuckDB — join espacial entre detecções e polígonos de referência
Fonte: Qiusheng Wu, *Spatial Data Management with DuckDB* (2025), p. 213-230

[ ] não validado — testar rodando

## O que faz
Join espacial no DuckDB (extensão spatial) funciona igual a um JOIN comum de SQL, mas em vez de comparar chaves (`a.id = b.id`) a condição de junção é uma função espacial que testa a relação geométrica entre duas geometrias (`ON ST_Intersects(a.geom, b.geom)`). Isso permite, por exemplo, cruzar polígonos de detecção de construção/desmatamento (saída do pipeline GEE) com camadas de referência — limites municipais, unidades de conservação, zonas de restrição — sem precisar de chave em comum, só de localização.

## Passos
1. Garantir que as duas tabelas estão na MESMA CRS antes do join (regra crítica — se não estiverem, o predicado espacial falha silenciosamente ou dá resultado errado). Reprojetar quando necessário:
   `SELECT ST_Transform(geom, 'EPSG:4326', 'EPSG:5070', true) AS geom FROM tabela`
   (o 4º argumento `always_xy=true` evita problema de ordem de eixo lat/lon vs lon/lat).
2. Join básico ponto-em-polígono ou polígono-em-polígono (ex.: detecção dentro de município):
   ```sql
   SELECT d.id AS deteccao_id, m.nome AS municipio
   FROM municipios AS m
   JOIN deteccoes AS d
     ON ST_Intersects(m.geom, d.geom)
   ```
3. Escolher o predicado certo conforme a pergunta:
   - `ST_Intersects` — relação mais geral (toca, sobrepõe ou contém); serve como "há alguma relação espacial?".
   - `ST_Contains(poligono, ponto)` / `ST_Within(ponto, poligono)` — quando se quer garantir que o objeto está totalmente dentro (equivalentes entre si, invertendo a ordem dos argumentos).
   - `ST_DWithin(a, b, distancia)` — join por proximidade/buffer (ex.: "detecções a menos de 200 m de estrada"), não exige toque direto. Atenção: produz relação um-para-muitos (uma detecção pode cair perto de vários polígonos), normalmente seguido de `GROUP BY` para agregar.
   - `ST_Touches` — só bordas coincidentes, sem sobreposição de interior.
4. Combinar filtro espacial com filtro de atributo no mesmo WHERE — o otimizador do DuckDB pode empurrar o filtro de atributo para antes do join espacial, reduzindo o custo:
   `WHERE d.confianca > 0.8 AND m.uf = 'PA'`
5. Para agregações após join de proximidade (ex.: contar detecções por polígono de referência), usar `GROUP BY` na coluna de identificação do polígono.

## Pontos de atenção
- CRS diferente entre as duas tabelas é a causa mais comum de join espacial "vazio" ou errado — sempre checar/homogeneizar antes.
- Distância em `ST_DWithin` é interpretada nas unidades da CRS (metros se for projeção UTM/Albers; graus se for EPSG:4326 — evitar usar `ST_DWithin` direto em lat/lon para medir metros).
- Ordem das tabelas em `FROM`/`JOIN` não muda o resultado num INNER JOIN, mas convenção é colocar a tabela de polígonos (o "container") no `FROM`.
- Para volumes grandes (milhões de polígonos de detecção), considerar materializar/persistir a versão já reprojetada em vez de reprojetar a cada execução de query — evita custo repetido de `ST_Transform`.
