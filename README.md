# Agente Satélite

**Measures. Double-checks. Explains.**

[![CI](https://github.com/cristiancsc34/GeoAgent/actions/workflows/ci.yml/badge.svg)](https://github.com/cristiancsc34/GeoAgent/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)

*[Leia em português](README.pt-BR.md)*

An AI agent for satellite analysis, built for Portuguese speakers. *Agente Satélite* is Portuguese for "satellite agent". You ask in plain words; the agent (Claude Code) **measures** in Google Earth Engine with the right official boundary, **double-checks** the number before handing it over, and **explains** it from notes that say what was actually tested. Under the hood there are three parts:

- **Python helpers** (`agente_satelite/`) for headless Earth Engine access through a service account, area measured on the ellipsoid (geodesic area, free of projection distortion), official Brazilian boundaries (IBGE 2022 census neighborhoods), client-supplied polygons (KML/KMZ/shapefile/GeoJSON/GPKG), and interactive HTML / static PNG map reports.
- **A Portuguese-language knowledge base** (`knowledge/`) of hand-written procedure notes on change detection, canopy height, cloud masking, accuracy assessment, InSAR, Brazilian reference datasets (MapBiomas, PRODES, DETER), DuckDB spatial SQL and more. Each note says what was actually tested and what was not.
- **Claude Code skills** (`.claude/skills/`):
  - `pesquisa-profunda` — deep research with **adversarial verification**: every finding is handed to a second agent whose job is to knock it down, then measured in Earth Engine when possible, then archived as a note.
  - `validar-entrega` — a checklist that runs before any number leaves for a report: independent cross-check, declared error margin, and the classic traps (clouds, seasonality, viewing angle, wrong boundary, deprecated dataset).

## Why it is only public now

Agente Satélite started in July 2026 and was used on real remote-sensing work before being opened. It stayed private on purpose: before inviting others, I wanted the helpers tested, the numbers checked on real areas and every note marked with what was and wasn't tested, so newcomers wouldn't run into errors. From here on, it grows with the people who use it.

## Who it is for

GIS analysts, students and researchers who want to do real geospatial analysis with AI agents, with a focus on **Brazil** and on **Portuguese speakers**. Also anyone studying AI agents who wants a real example of Claude Code skills with built-in verification. Code identifiers, notes and skills are in Portuguese; this README and the issue templates are in English so anyone can contribute.

## Why use it

- **Earth Engine from Python, no browser.** Run, schedule and hand scripts to Claude Code instead of pasting code into the Code Editor.
- **Areas measured correctly.** Area is computed on the ellipsoid (geodesic area), with no projection distortion. For Florianópolis the code gives 67,484.3 ha for the municipal boundary; IBGE states 67,484.4 ha. Area computed in degrees, or in a flat projection such as UTM, is silently wrong (UTM is off by up to 0.2%).
- **Official boundaries.** IBGE 2022 census neighborhoods. A lesson documented here: looking up neighborhood boundaries in OpenStreetMap by name got the area of two Florianópolis neighborhoods wrong by 67% and 124%.
- **An agent that tries to disprove itself.** `pesquisa-profunda` hands every finding to a second agent whose job is to knock it down; `validar-entrega` stops a number before it reaches a report.
- **Sourced and honest.** Every note cites its source (book and page, paper or official docs) and states its status: `validado` (actually run), `fontes verificadas` (numbers checked against the original publication) or `não validado` (not run yet).

## Why try it

- **About 10 minutes, free.** The Python package works on its own, with no Claude Code and no account: tests need no credentials and the IBGE neighborhood example needs no Earth Engine account. The skills need [Claude Code](https://claude.com/claude-code), which requires a paid Anthropic account.
- **See the pattern working.** Adversarial-verification skills are a way of using AI agents that applies well beyond GIS.
- **Your test improves it.** Bugs become issues; `good first issue` tickets are scoped for first-time open-source contributors.

```bash
git clone https://github.com/cristiancsc34/GeoAgent.git
cd GeoAgent
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                                   # offline, no credentials
python examples/bairros_ibge.py          # official IBGE neighborhoods + HTML map, no key at all
claude                                   # optional: opens Claude Code with the skills loaded
```

The neighborhood example produces this map (here, Florianópolis):

![The 91 official neighborhoods of Florianópolis according to IBGE, outlined in orange over satellite imagery. Much of the island has no outline.](docs/img/bairros-florianopolis.jpg)

*Florianópolis's 91 official neighborhoods (IBGE 2022 census) add up to 17,660 ha, only 26% of the municipality. Anyone using the sum of neighborhoods as "the city's area" would be off by almost four times. This is the kind of trap the toolkit documents and tests. Background: Esri World Imagery.*

## What you get

Lower barrier to AI-assisted remote sensing in Portuguese, classic mistakes turned into code and checklists, numbers that come from versioned scripts instead of clicks, and an MIT license you can use in a thesis, research, work or freelance projects.

## Installation

Requires Python 3.10 or newer.

```bash
git clone https://github.com/cristiancsc34/GeoAgent.git
cd GeoAgent
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .                 # add ".[dev]" for pytest + ruff, ".[duckdb]" for DuckDB
```

## Configuration

Earth Engine access uses a **service account** (no browser login). You need:

1. A Google Cloud project with the Earth Engine API enabled and registered for Earth Engine use.
2. A service account in that project with a JSON key, and that service account allowed to use Earth Engine.

Step-by-step sign-up links for this and other APIs: [knowledge/como-obter-acesso-apis.md](knowledge/como-obter-acesso-apis.md) (Portuguese). No key ships with this repository.

**Simplest:** save the key as `.secrets/ee-key.json` at the repository root. The folder exists and everything in it except its README is git-ignored. `conectar()` finds the file and reads the project ID from inside the key.

**Alternative**, to keep the key outside the repository: environment variables, which take precedence.

| Variable | Meaning |
|---|---|
| `EE_KEY_PATH` | Path to the service-account JSON key. |
| `EE_PROJECT` | Google Cloud project ID. Optional: defaults to the key's `project_id`. |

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

If no key is found, `conectar()` stops with a message that says where to put it.

## Minimal example: area of a municipality

```python
import ee
from agente_satelite.gee_helpers import conectar, aoi_municipio, somar_area_ha

conectar()  # finds .secrets/ee-key.json (or EE_KEY_PATH)
aoi = aoi_municipio("Florianopolis", estado="Santa Catarina")   # FAO GAUL level 2

print(aoi.area(maxError=1).divide(10000).getInfo(), "ha (polygon)")
print(somar_area_ha(ee.Image.constant(1).clip(aoi), aoi, escala=30).getInfo(), "ha (30 m pixels)")
```

The same thing as a script: `python examples/area_municipio.py`.

Official neighborhood boundaries (IBGE 2022 census) do not need Earth Engine for the area itself:

```python
from agente_satelite.limites import area_ha_ibge, bairro_ibge, bairros_do_municipio

area_ha_ibge("SC", "Florianópolis", "Centro")      # hectares, measured in the right SIRGAS 2000 UTM zone
tabela = bairros_do_municipio("SC", "Florianópolis")  # every neighborhood with its area, largest first
geom = bairro_ibge("SC", "Florianópolis", "Centro")  # ee.Geometry, ready to clip an analysis
```

The first call downloads the state's neighborhood file from IBGE and caches it in `./data` (or `GEO_DATA_DIR`).

## Using the skills in Claude Code

1. Open a terminal in the repository folder and run `claude`. Claude Code discovers the skills in `.claude/skills/` automatically.
2. Call a skill by name, `/pesquisa-profunda` or `/validar-entrega`, or just ask in plain language. Claude loads the matching skill by itself:
   - *"Dá para medir altura de árvore com erro abaixo de 2 m por satélite em Florianópolis?"* → `pesquisa-profunda`
   - *"Vou mandar este número de desmatamento num relatório, valida antes"* → `validar-entrega`
3. To use the skills in another project, copy the skill folders into that project's `.claude/skills/`, or into `~/.claude/skills/` to make them available everywhere.

The research skill relies on Claude Code's sub-agents for the parallel angles and the adversarial verification step, and on the Earth Engine helpers above for measuring.

## Repository layout

```
agente_satelite/   Python package (gee_helpers, limites, relatorio_mapa)
knowledge/
  README.md           index of the notes and the reference books
  como-obter-acesso-apis.md   where to sign up for each API (Earth Engine and others)
  notes/              procedure notes (PT-BR)
  indexes/            topic → page maps for three reference books (the books are NOT included)
  concept-maps/       Earth Engine JavaScript ↔ Python equivalences
.claude/skills/       Claude Code skills (PT-BR)
.secrets/             where YOUR keys go (ships empty; git-ignored)
examples/             runnable examples
  bairros_ibge.py       official neighborhoods + HTML map (no key)
  area_municipio.py     municipality area in Earth Engine (needs a key)
tests/                offline tests (no credentials needed)
docs/img/             README images
```

## Honest limits

- Notes marked `[ ] não validado` describe procedures that were not run yet. Treat them as a starting point.
- `aoi_municipio` uses FAO GAUL 2015, an approximate international boundary. For formal documents in Brazil use the IBGE boundary. Neighborhoods already have their own function; the IBGE municipal boundary does not yet (issue #3).
- IBGE's neighborhood layer only covers areas the city defined as official neighborhoods (26% of Florianópolis). And the official municipal boundary can include water: Florianópolis's includes its bays. Details in [knowledge/notes/limites-oficiais-ibge-osm.md](knowledge/notes/limites-oficiais-ibge-osm.md) (Portuguese).
- Earth Engine datasets get deprecated. If you see a deprecation warning, update the dataset ID before trusting a number.
- The knowledge base cites three books by Qiusheng Wu by title and page. It contains summaries in our own words, not book text, and the books are not distributed here.

## Contributing

Issues and pull requests are welcome, in Portuguese or English. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Issues labelled `good first issue` are a good entry point. Security problem: see [SECURITY.md](SECURITY.md). What changed in each version: [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE) © 2026 Cristian Crispim

Used it in a thesis, paper or report? GitHub's **Cite this repository** button (in the sidebar) generates the citation from [CITATION.cff](CITATION.cff).
