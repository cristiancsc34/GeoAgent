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
certo, o número final é ficção, por mais bonita que a imagem fique.

## A armadilha do nome (a mais perigosa)
Limite preciso NÃO adianta se a unidade tiver o nome errado. No IBGE, o bairro que leva o nome
popular de uma praia conhecida de Florianópolis é, na verdade, uma **planície rural** (94% verde),
NÃO a praia. A parte urbanizada fica em **dois outros bairros oficiais**, de nomes parecidos.
Sempre conferir o centroide/imagem do polígono antes de confiar que o nome bate com a área pedida.

## Como pegar o limite oficial (IBGE, automatizado)
1. GeoPackage de bairros por UF, Censo 2022:
   `https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/
   malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/bairros/gpkg/UF/<UF>/<UF>_bairros_CD2022.gpkg`
2. Colunas úteis: `NM_MUN` (município), `NM_BAIRRO` (bairro), `CD_BAIRRO` (código oficial),
   `geometry`. CRS de origem = EPSG:4674 (SIRGAS 2000 geográfico).
3. Para ÁREA em hectares, reprojetar para uma projeção métrica adequada à longitude (no toolkit,
   `crs_metrico()` escolhe a zona UTM SIRGAS 2000 certa; ex.: SC = EPSG:31982). `.area/10000`.
4. Já embrulhado em `geo_claude_toolkit/limites.py`: `bairro_ibge(uf, mun, bairro)`,
   `bairros_ibge(uf, mun, [lista])` (une vários), `area_ha_ibge(...)`.

## Mundo inteiro
Limite *legal* é sempre por país (cada um tem seu cadastro). A função global usa a melhor fonte
por local: IBGE no Brasil; `limite_osm(consulta)` (Nominatim) como fallback mundial não-oficial.
Fontes oficiais equivalentes noutros países (GADM global, ou o cadastro nacional de cada um) são
o passo a adicionar para trabalhar fora do Brasil. Ver [[catalogo-ferramentas-apis]].
