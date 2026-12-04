# Changelog

Mudanças relevantes do projeto. Formato baseado no [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões seguem o [Versionamento Semântico](https://semver.org/lang/pt-BR/).

*Notable changes to this project. Format based on Keep a Changelog; versions follow Semantic Versioning.*

## [Não lançado / Unreleased]

## [0.1.0] — 2026-12-04

Primeira versão pública. / First public release.

### Adicionado / Added

- `agente_satelite.gee_helpers`: acesso ao Earth Engine sem navegador por conta de serviço (`conectar`), com a chave achada em `EE_KEY_PATH` ou `.secrets/ee-key.json` e o projeto lido de dentro da chave quando `EE_PROJECT` não está definido; `aoi_municipio` (FAO GAUL) e `somar_area_ha`.
- `agente_satelite.limites`: limites oficiais do IBGE (bairros do Censo 2022) e do OpenStreetMap; área em hectares medida no elipsoide (`area_ha_geodesica`, sobreposições contadas uma vez); `crs_metrico` para operações em metros (SIRGAS 2000 UTM no Brasil, WGS 84 UTM fora, LAEA para polígonos largos); leitura de KML/KMZ (todas as pastas)/shapefile/GeoJSON/GPKG enviados por terceiros.
- `bairros_do_municipio`: todos os bairros oficiais de um município com a área de cada um, sem Earth Engine.
- `agente_satelite.relatorio_mapa`: mapa HTML interativo (folium) e PNG estático a partir de camadas do Earth Engine, com o crédito completo da imagem de satélite da Esri.
- Exemplos: `examples/bairros_ibge.py` (sem chave nenhuma) e `examples/area_municipio.py` (Earth Engine).
- Base de conhecimento em português (`knowledge/`): 21 notas de procedimento com fonte e status de validação, índices de três livros de referência por tópico e página (sem os livros), guia de cadastro das APIs.
- Skills do Claude Code: `pesquisa-profunda` (verificação adversarial) e `validar-entrega` (checklist antes de um número sair para relatório).
- Testes offline (sem credencial), CI com ruff e pytest em Python 3.10, 3.11, 3.12, 3.13 e 3.14, README bilíngue, guia de contribuição, código de conduta, política de segurança e arquivo de citação.

### Corrigido antes da versão / Fixed before release (auditoria independente de 2026-12-04)

- A área era calculada na UTM, que distorce até 0,2%. Agora é geodésica: em Florianópolis passou de 67.531,2 ha para 67.484,3 ha, a 0,15 ha do número do IBGE.
- KML/KMZ com várias pastas: só a primeira era lida (um arquivo com duas glebas de 109 ha dava 109 ha). Agora lê todas.
- `crs_metrico` ao norte do equador: as zonas 23 a 26 caíam em códigos do hemisfério sul.
- Cache do OpenStreetMap: "Centro, Florianópolis" e "Centro, São Paulo" caíam no mesmo arquivo.
- UF em minúsculas (`"sc"`) dava erro 404; agora funciona, e UF fora das 27 dá mensagem clara sem ir à internet.
- Segunda rodada da auditoria: pinos e linhas de um KML entravam no recorte enviado ao Earth Engine (agora ficam de fora, com aviso); GPKG com várias camadas lia só a primeira; KMZ com vários `.kml` agora avisa quais ignorou; o nome do arquivo de cache do OSM agora só tem letras e números (antes, uma consulta com "/" ou ".." podia quebrar o caminho ou gravar fora da pasta); polígono que cruza o antimeridiano (±180°) dava área negativa.
- Notas: o PRODES cobre todos os biomas, inclusive a Mata Atlântica (a nota dizia que não); o Kappa saiu das recomendações de acurácia (Pontius & Millones 2011; Olofsson et al. 2014); link quebrado do Planetary Computer.

### Medido / Measured

- Florianópolis: a malha municipal do IBGE 2022 medida pelo código (área geodésica) dá 67.484,3 ha; o IBGE declara 674,844 km² = 67.484,4 ha.
- Os 91 bairros oficiais de Florianópolis somam 17.659,8 ha, só 26% do município. A malha municipal inclui as águas das baías Norte e Sul.

[Não lançado / Unreleased]: https://github.com/cristiancsc34/GeoAgent/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/cristiancsc34/GeoAgent/releases/tag/v0.1.0
