# geo-claude-toolkit

*[Leia em português](README.pt-BR.md)*

A toolkit for doing remote-sensing work with **Claude Code** and **Google Earth Engine**:

- **Python helpers** (`geo_claude_toolkit/`) for headless Earth Engine access through a service account, area calculations that pick the right metric projection, official Brazilian boundaries (IBGE 2022 census neighborhoods), client-supplied polygons (KML/KMZ/shapefile/GeoJSON/GPKG), and interactive HTML / static PNG map reports.
- **A Portuguese-language knowledge base** (`knowledge/`) of hand-written procedure notes on change detection, canopy height, cloud masking, accuracy assessment, InSAR, Brazilian reference datasets (MapBiomas, PRODES, DETER), DuckDB spatial SQL and more. Each note says what was actually tested and what was not.
- **Claude Code skills** (`.claude/skills/`):
  - `pesquisa-profunda` — deep research with **adversarial verification**: every finding is handed to a second agent whose job is to knock it down, then measured in Earth Engine when possible, then archived as a note.
  - `validar-entrega` — a checklist that runs before any number leaves for a report: independent cross-check, declared error margin, and the classic traps (clouds, seasonality, viewing angle, wrong boundary, deprecated dataset).

## Who it is for

GIS analysts, students and researchers who want to do real geospatial analysis with AI agents, with a focus on **Brazil** and on **Portuguese speakers**. Code identifiers, notes and skills are in Portuguese; this README and the issue templates are in English so anyone can contribute.

## Installation

Requires Python 3.10 or newer.

```bash
git clone https://github.com/cristiancsc34/geo-claude-toolkit.git
cd geo-claude-toolkit
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .                 # add ".[dev]" for pytest + ruff, ".[duckdb]" for DuckDB
```

## Configuration

Earth Engine access uses a **service account** (no browser login). You need:

1. A Google Cloud project with the Earth Engine API enabled and registered for Earth Engine use.
2. A service account in that project with a JSON key, and that service account allowed to use Earth Engine.

Then set two environment variables:

| Variable | Meaning |
|---|---|
| `EE_KEY_PATH` | Path to the service-account JSON key. Keep it **outside** the repository and never commit it. |
| `EE_PROJECT` | Your Google Cloud project ID. |

```bash
# Linux / macOS
export EE_KEY_PATH="$HOME/keys/ee-service-account.json"
export EE_PROJECT="my-gcp-project"
```

```powershell
# Windows PowerShell
$env:EE_KEY_PATH = "C:\keys\ee-service-account.json"
$env:EE_PROJECT  = "my-gcp-project"
```

Optional: `GEO_DATA_DIR` sets where downloaded boundary files are cached (default `./data`).

If a variable is missing, `conectar()` stops with a message that names it.

## Minimal example: area of a municipality

```python
import ee
from geo_claude_toolkit.gee_helpers import conectar, aoi_municipio, somar_area_ha

conectar()  # reads EE_KEY_PATH and EE_PROJECT
aoi = aoi_municipio("Florianopolis", estado="Santa Catarina")   # FAO GAUL level 2

print(aoi.area(maxError=1).divide(10000).getInfo(), "ha (polygon)")
print(somar_area_ha(ee.Image.constant(1).clip(aoi), aoi, escala=30).getInfo(), "ha (30 m pixels)")
```

The same thing as a script: `python examples/area_municipio.py`.

Official neighborhood boundaries (IBGE 2022 census) do not need Earth Engine for the area itself:

```python
from geo_claude_toolkit.limites import area_ha_ibge, bairro_ibge

area_ha_ibge("SC", "Florianópolis", "Centro")      # hectares, measured in the right SIRGAS 2000 UTM zone
geom = bairro_ibge("SC", "Florianópolis", "Centro")  # ee.Geometry, ready to clip an analysis
```

## Using the skills in Claude Code

1. Open a terminal in the repository folder and run `claude`. Claude Code discovers the skills in `.claude/skills/` automatically.
2. Call a skill by name, `/pesquisa-profunda` or `/validar-entrega`, or just ask in plain language. Claude loads the matching skill by itself:
   - *"Dá para medir altura de árvore com erro abaixo de 2 m por satélite em Florianópolis?"* → `pesquisa-profunda`
   - *"Vou mandar este número de desmatamento num relatório, valida antes"* → `validar-entrega`
3. To use the skills in another project, copy the skill folders into that project's `.claude/skills/`, or into `~/.claude/skills/` to make them available everywhere.

The research skill relies on Claude Code's sub-agents for the parallel angles and the adversarial verification step, and on the Earth Engine helpers above for measuring.

## Repository layout

```
geo_claude_toolkit/   Python package (gee_helpers, limites, relatorio_mapa)
knowledge/
  README.md           index of the notes and the reference books
  notes/              procedure notes (PT-BR)
  indexes/            topic → page maps for three reference books (the books are NOT included)
  concept-maps/       Earth Engine JavaScript ↔ Python equivalences
.claude/skills/       Claude Code skills (PT-BR)
examples/             runnable examples
tests/                offline tests (no credentials needed)
```

## Honest limits

- Notes marked `[ ] não validado` describe procedures that were not run yet. Treat them as a starting point.
- `aoi_municipio` uses FAO GAUL 2015, an approximate international boundary. For formal documents in Brazil use the IBGE boundary.
- Earth Engine datasets get deprecated. If you see a deprecation warning, update the dataset ID before trusting a number.
- The knowledge base cites three books by Qiusheng Wu by title and page. It contains summaries in our own words, not book text, and the books are not distributed here.

## Contributing

Issues and pull requests are welcome, in Portuguese or English. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Issues labelled `good first issue` are a good entry point.

## License

[MIT](LICENSE) © 2026 Cristian Crispim
