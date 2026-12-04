# Agente Satélite

**Mede. Confere. Explica.**

[![CI](https://github.com/cristiancsc34/GeoAgent/actions/workflows/ci.yml/badge.svg)](https://github.com/cristiancsc34/GeoAgent/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)

*[Read in English](README.md)*

Um agente de IA para análise de satélite em português. Você pede com suas palavras; o agente (Claude Code) **mede** no Google Earth Engine com o limite oficial certo, **confere** o número antes de entregar e **explica** com base em notas que dizem o que foi testado. Por dentro, são três peças:

- **Helpers em Python** (`agente_satelite/`) para acessar o Earth Engine sem navegador (via conta de serviço), calcular área no elipsoide (área geodésica, sem a distorção das projeções), usar limites oficiais do Brasil (bairros do Censo 2022 do IBGE), ler polígonos enviados por terceiros (KML/KMZ/shapefile/GeoJSON/GPKG) e gerar mapas HTML interativos e PNG estáticos.
- **Uma base de conhecimento em português** (`knowledge/`) com notas de procedimento escritas à mão: detecção de mudança, altura de dossel, máscara de nuvem, avaliação de acurácia, InSAR, datasets brasileiros de referência (MapBiomas, PRODES, DETER), SQL espacial com DuckDB e mais. Cada nota diz o que foi testado de verdade e o que não foi.
- **Skills do Claude Code** (`.claude/skills/`):
  - `pesquisa-profunda` — pesquisa a fundo com **verificação adversarial**: cada achado vai para um segundo agente cuja tarefa é derrubá-lo; depois, quando dá, mede-se no Earth Engine; por fim, o resultado vira nota.
  - `validar-entrega` — checklist que roda antes de qualquer número sair para um relatório: cruzamento com fonte independente, margem de erro declarada e as armadilhas clássicas (nuvem, sazonalidade, ângulo de visada, limite errado, dataset descontinuado).

## Por que só agora

O Agente Satélite nasceu em julho de 2026 e foi usado em trabalho real de sensoriamento remoto antes de ser aberto. Ficou privado de propósito: antes de chamar outras pessoas, eu quis os helpers testados, os números conferidos em área real e cada nota marcada com o que foi testado e o que não foi, para quem chegar não esbarrar em erro. A partir de agora, a ideia é crescer junto com quem usa.

## Para quem é

Analistas de GIS, estudantes e pesquisadores que querem fazer análise geoespacial de verdade com agentes de IA, com foco no **Brasil** e em quem fala **português**. Também serve a quem estuda agentes de IA e quer um exemplo real de skills do Claude Code com verificação embutida.

## Por que usar

- **Earth Engine em Python, sem abrir o navegador.** Em vez de colar código no Code Editor, você roda um script, agenda e deixa o Claude Code trabalhar com ele.
- **Área medida do jeito certo.** A área é calculada no elipsoide (área geodésica), sem a distorção de projeção nenhuma. Em Florianópolis, o código dá 67.484,3 ha para a malha municipal; o IBGE declara 67.484,4 ha. Área calculada em graus, ou numa projeção plana como a UTM, dá número errado sem avisar (a UTM erra até 0,2%).
- **Limite oficial, não aproximado.** Traz os bairros do Censo 2022 do IBGE. Lição documentada aqui: buscar o limite de bairro no OpenStreetMap pelo nome errou a área de dois bairros de Florianópolis em 67% e 124%.
- **IA que tenta se desmentir antes de responder.** A skill `pesquisa-profunda` manda cada achado para um segundo agente cuja tarefa é derrubá-lo. A `validar-entrega` barra o número antes de ele ir para um relatório: fonte independente, margem de erro, nuvem, sazonalidade, limite errado, dataset descontinuado.
- **Em português, com fonte e com status.** Cada nota cita a fonte (livro e página, artigo ou documentação oficial) e diz o status: `validado` (rodado de verdade), `fontes verificadas` (números conferidos na publicação original) ou `não validado`.

## Por que testar

- **Leva uns 10 minutos e não custa nada.** O pacote Python funciona sozinho, sem Claude Code e sem conta nenhuma: os testes rodam sem credencial (`pytest`) e o exemplo de bairros do IBGE roda sem Earth Engine, só com internet. As skills pedem o [Claude Code](https://claude.com/claude-code), que exige uma conta paga da Anthropic.
- **Você vê o padrão funcionando.** Skills com verificação adversarial são uma forma de usar agente de IA que vale fora do GIS. Aqui elas estão aplicadas num problema real, com o código ao lado.
- **Seu teste melhora o kit.** Erro encontrado vira issue; ideia vira melhoria. As issues marcadas `good first issue` são pensadas para quem quer fazer a primeira contribuição open source.

Roteiro de teste rápido:

```bash
git clone https://github.com/cristiancsc34/GeoAgent.git
cd GeoAgent
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                                   # testes offline, sem credencial
python examples/bairros_ibge.py          # bairros oficiais do IBGE + mapa HTML, sem chave nenhuma
claude                                   # opcional: abre o Claude Code com as skills carregadas
```

O exemplo de bairros gera este mapa (aqui, Florianópolis):

![Os 91 bairros oficiais de Florianópolis segundo o IBGE, contornados em laranja sobre imagem de satélite. Boa parte da ilha fica sem contorno.](docs/img/bairros-florianopolis.jpg)

*Os 91 bairros oficiais de Florianópolis (IBGE, Censo 2022) somam 17.660 ha, só 26% do município. Quem usasse a soma dos bairros como "área da cidade" erraria por quase quatro vezes. É esse tipo de armadilha que o kit documenta e testa. Fundo: Esri World Imagery.*

## O que você ganha

- **Menos barreira:** sensoriamento remoto com IA explicado em português, do cadastro da API ao número final.
- **Menos erro clássico:** as armadilhas mais comuns viraram checklist e código, não dependem de memória.
- **Reprodutibilidade:** o número sai de um script versionado, não de cliques que ninguém consegue refazer.
- **Liberdade de uso:** licença MIT. Pode usar em TCC, pesquisa, trabalho ou freelance; só mantenha o aviso de licença.
- **Ponto de partida para contribuir:** código pequeno, testado e documentado, bom para aprender e propor melhorias.

## Instalação

Precisa de Python 3.10 ou mais novo.

```bash
git clone https://github.com/cristiancsc34/GeoAgent.git
cd GeoAgent
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .                 # ".[dev]" traz pytest + ruff; ".[duckdb]" traz o DuckDB
```

O `pip install -e .` instala o pacote em "modo editável": você pode mexer no código e a mudança vale na hora, sem reinstalar.

## Configuração

O acesso ao Earth Engine usa uma **conta de serviço** (uma "conta de robô" do Google Cloud, sem login no navegador). Você precisa de:

1. Um projeto no Google Cloud com a API do Earth Engine ativada e registrado para uso do Earth Engine.
2. Uma conta de serviço nesse projeto, com uma chave JSON, autorizada a usar o Earth Engine.

O passo a passo, com os links de cadastro desta e das outras APIs, está em [knowledge/como-obter-acesso-apis.md](knowledge/como-obter-acesso-apis.md). Nenhuma chave vem neste repositório: cada pessoa usa a sua.

**Jeito mais simples:** salve a chave como `.secrets/ee-key.json` na raiz do repositório. A pasta já existe e o git ignora tudo o que estiver nela, exceto o README. `conectar()` acha o arquivo sozinho e lê o ID do projeto de dentro da chave.

**Alternativa**, para guardar a chave fora do repositório: use variáveis de ambiente, que têm prioridade sobre a pasta.

| Variável | O que é |
|---|---|
| `EE_KEY_PATH` | Caminho do JSON da conta de serviço. |
| `EE_PROJECT` | ID do projeto no Google Cloud. Opcional: se faltar, vale o `project_id` de dentro da chave. |
| `GEO_DATA_DIR` | Opcional. Onde os arquivos de limite baixados ficam guardados (padrão `./data`). |

```bash
# Linux / macOS
export EE_KEY_PATH="$HOME/chaves/ee-conta-servico.json"
export EE_PROJECT="meu-projeto-gcp"
```

```powershell
# Windows PowerShell
$env:EE_KEY_PATH = "C:\chaves\ee-conta-servico.json"
$env:EE_PROJECT  = "meu-projeto-gcp"
```

Se não achar a chave, `conectar()` para com uma mensagem dizendo onde colocá-la.

## Exemplo mínimo: área de um município

```python
import ee
from agente_satelite.gee_helpers import conectar, aoi_municipio, somar_area_ha

conectar()  # acha .secrets/ee-key.json (ou EE_KEY_PATH)
aoi = aoi_municipio("Florianopolis", estado="Santa Catarina")   # FAO GAUL nível 2

print(aoi.area(maxError=1).divide(10000).getInfo(), "ha (polígono)")
print(somar_area_ha(ee.Image.constant(1).clip(aoi), aoi, escala=30).getInfo(), "ha (pixels de 30 m)")
```

O mesmo, como script: `python examples/area_municipio.py`.

Limite oficial de bairro (IBGE, Censo 2022), sem precisar do Earth Engine para a área:

```python
from agente_satelite.limites import area_ha_ibge, bairro_ibge, bairros_do_municipio

area_ha_ibge("SC", "Florianópolis", "Centro")      # hectares, na zona UTM SIRGAS 2000 certa
tabela = bairros_do_municipio("SC", "Florianópolis")  # todos os bairros, com área, do maior ao menor
geom = bairro_ibge("SC", "Florianópolis", "Centro")  # ee.Geometry, pronto para recortar a análise
```

Na primeira vez, o arquivo de bairros do estado é baixado do IBGE e guardado em `./data` (ou em `GEO_DATA_DIR`) para as próximas.

## Como usar as skills no Claude Code

1. Abra um terminal na pasta do repositório e rode `claude`. O Claude Code encontra sozinho as skills em `.claude/skills/`.
2. Chame pelo nome, `/pesquisa-profunda` ou `/validar-entrega`, ou só peça com suas palavras. O Claude escolhe a skill certa:
   - *"Dá para medir altura de árvore com erro abaixo de 2 m por satélite em Florianópolis?"* → `pesquisa-profunda`
   - *"Vou mandar este número de desmatamento num relatório, valida antes"* → `validar-entrega`
3. Para usar as skills em outro projeto, copie as pastas para o `.claude/skills/` desse projeto, ou para `~/.claude/skills/` para valer em todos.

A skill de pesquisa usa os sub-agentes do Claude Code para os ângulos em paralelo e para a verificação adversarial, e os helpers do Earth Engine para medir.

## Estrutura

```
agente_satelite/   pacote Python (gee_helpers, limites, relatorio_mapa)
knowledge/
  README.md           índice das notas e dos livros de referência
  como-obter-acesso-apis.md   onde cadastrar cada API (Earth Engine e outras)
  notes/              notas de procedimento
  indexes/            mapa tópico → página de três livros de referência (os livros NÃO estão aqui)
  concept-maps/       equivalências Earth Engine JavaScript ↔ Python
.claude/skills/       skills do Claude Code
.secrets/             onde guardar SUAS chaves (vem vazia; ignorada pelo git)
examples/             exemplos prontos para rodar
  bairros_ibge.py       bairros oficiais + mapa HTML (sem chave)
  area_municipio.py     área de um município no Earth Engine (precisa de chave)
tests/                testes offline (não precisam de credencial)
docs/img/             imagens do README
```

## Limites, ditos com honestidade

- Notas marcadas `[ ] não validado` descrevem procedimentos que ainda não foram rodados. Use como ponto de partida.
- `aoi_municipio` usa o FAO GAUL 2015, um limite internacional aproximado. Para documento formal no Brasil, use o limite do IBGE. Os bairros já têm função própria; a malha municipal do IBGE ainda não (issue #3).
- A malha de bairros do IBGE só cobre onde a prefeitura definiu bairro oficial (em Florianópolis, 26% do município). E a malha municipal oficial pode incluir água: a de Florianópolis inclui as baías. Detalhes em [knowledge/notes/limites-oficiais-ibge-osm.md](knowledge/notes/limites-oficiais-ibge-osm.md).
- Datasets do Earth Engine são descontinuados. Se aparecer aviso de deprecation, atualize o ID antes de confiar no número.
- A base de conhecimento cita três livros de Qiusheng Wu por título e página. Ela traz resumos com palavras próprias, não texto dos livros, e os livros não são distribuídos aqui.

## Como contribuir

Issues e pull requests são bem-vindos, em português ou inglês. Veja o [CONTRIBUTING.md](CONTRIBUTING.md) e o [Código de Conduta](CODE_OF_CONDUCT.md). Issues com a etiqueta `good first issue` são uma boa porta de entrada. Problema de segurança: veja o [SECURITY.md](SECURITY.md). O que mudou em cada versão: [CHANGELOG.md](CHANGELOG.md).

## Licença

[MIT](LICENSE) © 2026 Cristian Crispim

Usou num TCC, artigo ou relatório? O botão **Cite this repository**, na lateral do GitHub, gera a citação (dados em [CITATION.cff](CITATION.cff)).
