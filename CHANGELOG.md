# Changelog

Mudanças relevantes do projeto. Formato baseado no [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões seguem o [Versionamento Semântico](https://semver.org/lang/pt-BR/).

*Notable changes to this project. Format based on Keep a Changelog; versions follow Semantic Versioning.*

## [Não lançado / Unreleased]

## [0.1.0] — 2026-12-04

Primeira versão pública. / First public release.

### Adicionado / Added

- `agente_satelite.gee_helpers`: acesso ao Earth Engine sem navegador por conta de serviço (`conectar`), com a chave achada em `EE_KEY_PATH` ou `.secrets/ee-key.json` e o projeto lido de dentro da chave quando `EE_PROJECT` não está definido; `aoi_municipio` (FAO GAUL) e `somar_area_ha`.
- `agente_satelite.limites`: limites oficiais do IBGE (bairros do Censo 2022) e do OpenStreetMap; área em hectares na projeção métrica certa (`crs_metrico`: SIRGAS 2000 UTM no Brasil, WGS 84 UTM fora, LAEA para polígonos largos); leitura de KML/KMZ/shapefile/GeoJSON/GPKG enviados por terceiros.
- `bairros_do_municipio`: todos os bairros oficiais de um município com a área de cada um, sem Earth Engine.
- `agente_satelite.relatorio_mapa`: mapa HTML interativo (folium) e PNG estático a partir de camadas do Earth Engine, com o crédito completo da imagem de satélite da Esri.
- Exemplos: `examples/bairros_ibge.py` (sem chave nenhuma) e `examples/area_municipio.py` (Earth Engine).
- Base de conhecimento em português (`knowledge/`): 21 notas de procedimento com fonte e status de validação, índices de três livros de referência por tópico e página (sem os livros), guia de cadastro das APIs.
- Skills do Claude Code: `pesquisa-profunda` (verificação adversarial) e `validar-entrega` (checklist antes de um número sair para relatório).
- Testes offline (sem credencial), CI com ruff e pytest, README bilíngue, guia de contribuição, código de conduta, política de segurança e arquivo de citação.

### Medido / Measured

- Florianópolis: a malha municipal do IBGE 2022 medida pelo código dá 67.531,2 ha; o IBGE declara 674,844 km² (diferença de 0,07%).
- Os 91 bairros oficiais de Florianópolis somam 17.672 ha, só 26% do município. A malha municipal inclui as águas das baías Norte e Sul.

[Não lançado / Unreleased]: https://github.com/cristiancsc34/GeoAgent/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/cristiancsc34/GeoAgent/releases/tag/v0.1.0
