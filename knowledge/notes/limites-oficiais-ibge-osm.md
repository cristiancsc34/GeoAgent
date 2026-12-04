# Limites administrativos: OSM vs IBGE oficial (e a armadilha do nome)
Fonte: trabalho validado rodando em 2026-07-14 (comparativo de área verde entre dois bairros de Florianópolis).

[x] validado — testado com dados reais de Florianópolis

## Regra de ouro
Para qualquer número que vá a **documento oficial/legal no Brasil**, o limite tem que vir do
**IBGE** (malha de bairros do Censo 2022), nunca do OpenStreetMap. OSM é colaborativo — serve
para exploração e para países sem fonte oficial automatizada, mas não é prova.

## Quanto isso muda (medido de verdade)
Mesma pergunta ("qual bairro tem mais verde"), a resposta MUDOU a cada refino de limite:
- Retângulo no olho → um resultado
- OSM (polígono colaborativo) → outro
- IBGE oficial → outro ainda
Áreas: nos dois bairros testados, o OSM inflava 67% e 124% vs o oficial. Ou seja: sem limite
certo, o número final é ficção, por mais bonita que a imagem fique. (Medido no trabalho de
2026-07-14; o script dessa comparação não está neste repositório.)

## A armadilha do nome (a mais perigosa)
Limite preciso NÃO adianta se a unidade tiver o nome errado. No IBGE, o bairro que leva o nome
popular de uma praia conhecida de Florianópolis é, na verdade, uma **planície rural** (94% verde),
NÃO a praia. A parte urbanizada fica em **dois outros bairros oficiais**, de nomes parecidos.
Sempre conferir o centroide/imagem do polígono antes de confiar que o nome bate com a área pedida.

## Duas armadilhas de cobertura (medido em 2026-12-04)
[x] validado — malhas oficiais do IBGE 2022, Florianópolis

- **Bairros não cobrem o município inteiro.** O IBGE só desenha bairro onde a prefeitura definiu
  bairro oficial. Em Florianópolis, os 91 bairros (espalhados pelos 12 distritos) somam
  **17.659,8 ha, só 26,2%** do município. Somar bairros para obter "a área da cidade" erra feio.
- **A área do município no IBGE inclui água.** A malha municipal 2022 de Florianópolis mede
  **67.484,3 ha** pela área geodésica (o IBGE declara 674,844 km² = 67.484,4 ha), mas pontos no
  meio das baías Norte e Sul caem **dentro** do polígono. Para análise de terra (vegetação,
  área construída), recorte a água antes, ou as porcentagens ficam diluídas.

## Área: medir no elipsoide, não na projeção (medido em 2026-12-04)
[x] validado — malha municipal IBGE 2022, Florianópolis

Toda projeção plana distorce área. A UTM encolhe tudo em 0,04% de lado no meridiano central
(fator 0,9996) e estica até ~0,1% de lado na borda da zona: na área, isso vai de **-0,08% a
+0,19%**. Florianópolis fica a 2,5° do meridiano central da zona 22S, e a conta na UTM dava
**67.531,2 ha, 47 ha (0,07%) a mais** que o IBGE. A mesma malha medida no elipsoide (área
geodésica, `pyproj.Geod`, elipsoide GRS80 do SIRGAS 2000) dá **67.484,3 ha, a 0,15 ha do
número oficial**.

Uma versão anterior desta nota tratava os 0,07% como "concordância" com o IBGE. Era o erro da
própria projeção. Desde 2026-12-04, toda área do kit é geodésica (`area_ha_geodesica`).

`limites.bairros_do_municipio(uf, municipio)` devolve todos os bairros com a área de cada um, e
`examples/bairros_ibge.py` imprime a tabela e gera o mapa, sem precisar de chave nenhuma.

## Como pegar o limite oficial (IBGE, automatizado)
1. GeoPackage de bairros por UF, Censo 2022:
   `https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/
   malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/bairros/gpkg/UF/<UF>/<UF>_bairros_CD2022.gpkg`
2. Colunas úteis: `NM_MUN` (município), `NM_BAIRRO` (bairro), `CD_BAIRRO` (código oficial),
   `geometry`. CRS de origem = EPSG:4674 (SIRGAS 2000 geográfico).
3. Para ÁREA em hectares, medir no elipsoide: `limites.area_ha_geodesica(gdf)` (aceita
   qualquer CRS e conta sobreposições uma vez só). Para operações em metros (buffer,
   simplificação), `crs_metrico()` escolhe a zona UTM SIRGAS 2000 certa (ex.: SC = EPSG:31982).
4. Já embrulhado em `agente_satelite/limites.py`: `bairro_ibge(uf, mun, bairro)`,
   `bairros_ibge(uf, mun, [lista])` (une vários), `area_ha_ibge(...)`,
   `bairros_do_municipio(uf, mun)` (todos, com área).

## Mundo inteiro
Limite *legal* é sempre por país (cada um tem seu cadastro). A função global usa a melhor fonte
por local: IBGE no Brasil; `limite_osm(consulta)` (Nominatim) como fallback mundial não-oficial.
Fontes oficiais equivalentes noutros países (GADM global, ou o cadastro nacional de cada um) são
o passo a adicionar para trabalhar fora do Brasil. Ver [catálogo de ferramentas e APIs](../catalogo-ferramentas-apis.md).
