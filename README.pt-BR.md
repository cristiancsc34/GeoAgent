# geo-claude-toolkit

*[Read in English](README.md)*

Um kit para fazer sensoriamento remoto com o **Claude Code** e o **Google Earth Engine**:

- **Helpers em Python** (`geo_claude_toolkit/`) para acessar o Earth Engine sem navegador (via conta de serviço), calcular área na projeção métrica certa, usar limites oficiais do Brasil (bairros do Censo 2022 do IBGE), ler polígonos enviados por terceiros (KML/KMZ/shapefile/GeoJSON/GPKG) e gerar mapas HTML interativos e PNG estáticos.
- **Uma base de conhecimento em português** (`knowledge/`) com notas de procedimento escritas à mão: detecção de mudança, altura de dossel, máscara de nuvem, avaliação de acurácia, InSAR, datasets brasileiros de referência (MapBiomas, PRODES, DETER), SQL espacial com DuckDB e mais. Cada nota diz o que foi testado de verdade e o que não foi.
- **Skills do Claude Code** (`.claude/skills/`):
  - `pesquisa-profunda` — pesquisa a fundo com **verificação adversarial**: cada achado vai para um segundo agente cuja tarefa é derrubá-lo; depois, quando dá, mede-se no Earth Engine; por fim, o resultado vira nota.
  - `validar-entrega` — checklist que roda antes de qualquer número sair para um relatório: cruzamento com fonte independente, margem de erro declarada e as armadilhas clássicas (nuvem, sazonalidade, ângulo de visada, limite errado, dataset descontinuado).

## Para quem é

Analistas de GIS, estudantes e pesquisadores que querem fazer análise geoespacial de verdade com agentes de IA, com foco no **Brasil** e em quem fala **português**.

## Instalação

Precisa de Python 3.10 ou mais novo.

```bash
git clone https://github.com/cristiancsc34/geo-claude-toolkit.git
cd geo-claude-toolkit
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .                 # ".[dev]" traz pytest + ruff; ".[duckdb]" traz o DuckDB
```

O `pip install -e .` instala o pacote em "modo editável": você pode mexer no código e a mudança vale na hora, sem reinstalar.

## Configuração

O acesso ao Earth Engine usa uma **conta de serviço** (uma "conta de robô" do Google Cloud, sem login no navegador). Você precisa de:

1. Um projeto no Google Cloud com a API do Earth Engine ativada e registrado para uso do Earth Engine.
2. Uma conta de serviço nesse projeto, com uma chave JSON, autorizada a usar o Earth Engine.

Depois, defina duas variáveis de ambiente:

| Variável | O que é |
|---|---|
| `EE_KEY_PATH` | Caminho do JSON da conta de serviço. Guarde **fora** do repositório e nunca faça commit dele. |
| `EE_PROJECT` | ID do seu projeto no Google Cloud. |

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

Opcional: `GEO_DATA_DIR` define onde os arquivos de limite baixados ficam guardados (padrão `./data`).

Se faltar alguma variável, `conectar()` para com uma mensagem dizendo qual.

## Exemplo mínimo: área de um município

```python
import ee
from geo_claude_toolkit.gee_helpers import conectar, aoi_municipio, somar_area_ha

conectar()  # lê EE_KEY_PATH e EE_PROJECT
aoi = aoi_municipio("Florianopolis", estado="Santa Catarina")   # FAO GAUL nível 2

print(aoi.area(maxError=1).divide(10000).getInfo(), "ha (polígono)")
print(somar_area_ha(ee.Image.constant(1).clip(aoi), aoi, escala=30).getInfo(), "ha (pixels de 30 m)")
```

O mesmo, como script: `python examples/area_municipio.py`.

Limite oficial de bairro (IBGE, Censo 2022), sem precisar do Earth Engine para a área:

```python
from geo_claude_toolkit.limites import area_ha_ibge, bairro_ibge

area_ha_ibge("SC", "Florianópolis", "Centro")      # hectares, na zona UTM SIRGAS 2000 certa
geom = bairro_ibge("SC", "Florianópolis", "Centro")  # ee.Geometry, pronto para recortar a análise
```

## Como usar as skills no Claude Code

1. Abra um terminal na pasta do repositório e rode `claude`. O Claude Code encontra sozinho as skills em `.claude/skills/`.
2. Chame pelo nome, `/pesquisa-profunda` ou `/validar-entrega`, ou só peça com suas palavras. O Claude escolhe a skill certa:
   - *"Dá para medir altura de árvore com erro abaixo de 2 m por satélite em Florianópolis?"* → `pesquisa-profunda`
   - *"Vou mandar este número de desmatamento num relatório, valida antes"* → `validar-entrega`
3. Para usar as skills em outro projeto, copie as pastas para o `.claude/skills/` desse projeto, ou para `~/.claude/skills/` para valer em todos.

A skill de pesquisa usa os sub-agentes do Claude Code para os ângulos em paralelo e para a verificação adversarial, e os helpers do Earth Engine para medir.

## Estrutura

```
geo_claude_toolkit/   pacote Python (gee_helpers, limites, relatorio_mapa)
knowledge/
  README.md           índice das notas e dos livros de referência
  notes/              notas de procedimento
  indexes/            mapa tópico → página de três livros de referência (os livros NÃO estão aqui)
  concept-maps/       equivalências Earth Engine JavaScript ↔ Python
.claude/skills/       skills do Claude Code
examples/             exemplos prontos para rodar
tests/                testes offline (não precisam de credencial)
```

## Limites, ditos com honestidade

- Notas marcadas `[ ] não validado` descrevem procedimentos que ainda não foram rodados. Use como ponto de partida.
- `aoi_municipio` usa o FAO GAUL 2015, um limite internacional aproximado. Para documento formal no Brasil, use o limite do IBGE.
- Datasets do Earth Engine são descontinuados. Se aparecer aviso de deprecation, atualize o ID antes de confiar no número.
- A base de conhecimento cita três livros de Qiusheng Wu por título e página. Ela traz resumos com palavras próprias, não texto dos livros, e os livros não são distribuídos aqui.

## Como contribuir

Issues e pull requests são bem-vindos, em português ou inglês. Veja o [CONTRIBUTING.md](CONTRIBUTING.md) e o [Código de Conduta](CODE_OF_CONDUCT.md). Issues com a etiqueta `good first issue` são uma boa porta de entrada.

## Licença

[MIT](LICENSE) © 2026 Cristian Crispim
