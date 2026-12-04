# Como obter acesso a cada API — os caminhos de cadastro

Este repositório **não traz nenhuma chave**. Esta página mostra onde cada um
consegue a sua, com a própria conta.

- O código do toolkit só **exige** o Earth Engine. As outras APIs são caminhos
  para quem quiser ir além (outras fontes de imagem, modelos de IA, automação).
- Links oficiais conferidos em julho de 2026. Preço e cota mudam: confira no
  site antes de contar com eles.

**Onde guardar a chave:** em `.secrets/` (pasta ignorada pelo git). Para o Earth
Engine, o nome esperado é `.secrets/ee-key.json`; veja o [README da pasta](../.secrets/README.md).
Nunca coloque chave, token ou senha em nota, script, issue ou commit.

## Para usar o toolkit

| Serviço | Onde conseguir | O que você ganha | Custo |
|---|---|---|---|
| **Claude Code** | Instalação e planos: [code.claude.com/docs](https://code.claude.com/docs) | O agente que usa as skills de `.claude/skills/` | Precisa de assinatura do Claude ou de conta na API da Anthropic |
| **Google Cloud / Earth Engine** | Crie um projeto em [console.cloud.google.com](https://console.cloud.google.com/), ative a API do Earth Engine e registre o projeto para uso do Earth Engine. Depois crie a conta de serviço e a chave: IAM e administrador → Contas de serviço → Chaves → Adicionar chave → JSON. Guia oficial: [developers.google.com/earth-engine/guides/service_account](https://developers.google.com/earth-engine/guides/service_account) | Arquivo JSON para rodar o Earth Engine sem navegador (headless) | Grátis para uso não comercial e pesquisa; uso comercial tem termos próprios, confira antes |

## Para automatizar e usar modelos prontos

| Serviço | Onde conseguir | O que você ganha | Custo |
|---|---|---|---|
| **GitHub** | Conta: [github.com/join](https://github.com/join) → token: [github.com/settings/tokens](https://github.com/settings/tokens) | Token de acesso e GitHub Actions (rodar script em horário fixo) | Grátis para uso básico |
| **Hugging Face** | Conta: [huggingface.co/join](https://huggingface.co/join) → token: [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) | Pesos de modelos abertos (SAM, Moondream, Clay e outros citados no livro *GeoAI with Python*) | Grátis para a maioria dos modelos abertos |

## Fontes de imagem alternativas ao Earth Engine

| Serviço | Onde conseguir | O que você ganha | Custo |
|---|---|---|---|
| **Microsoft Planetary Computer** | Sem cadastro: a biblioteca Python `planetary-computer` gera sozinha o token de leitura (`planetary_computer.sign`). Veja [Using tokens for data access](https://planetarycomputer.microsoft.com/docs/concepts/sas/). O antigo portal de chaves de assinatura não respondia em 2026-12-04. | Leitura do catálogo STAC e dos arquivos (Sentinel, Landsat e outros) | Grátis |
| **Copernicus Data Space Ecosystem** (fonte oficial da ESA para Sentinel-1 e Sentinel-2) | Cadastro: [dataspace.copernicus.eu](https://dataspace.copernicus.eu/) → "Register". Credencial de API (cliente OAuth) nas configurações de usuário do [Sentinel Hub Dashboard](https://www.sentinel-hub.com/explore/copernicus-data-space-ecosystem/) | Client ID + secret para STAC, openEO e Sentinel Hub API | Grátis, com cota |
| **NASA Earthdata** (dados como EMIT e PACE) | [urs.earthdata.nasa.gov](https://urs.earthdata.nasa.gov/) → "Register" | Login usado pela biblioteca Python `earthaccess` | Grátis |
| **USGS EarthExplorer / API M2M** (Landsat fora do Earth Engine) | Conta: [ers.cr.usgs.gov](https://ers.cr.usgs.gov/) → pedido de acesso M2M: [ers.cr.usgs.gov/profile/access](https://ers.cr.usgs.gov/profile/access) (escolha "MACHINE"; **a aprovação leva alguns dias**) | API de busca e download de Landsat | Grátis |

## Nicho

| Serviço | Onde conseguir | O que você ganha | Custo |
|---|---|---|---|
| **Moondream Cloud** (modelo que "conversa" com a imagem) | [console.moondream.ai](https://console.moondream.ai/) (login com Google ou GitHub) | Chave de API | Tinha crédito mensal grátis em julho de 2026; depois, pago por uso |
| **MotherDuck** (DuckDB na nuvem) | [motherduck.com](https://motherduck.com/) | DuckDB sem depender do seu computador | Tem plano grátis |

## Não precisa de cadastro

- **IBGE** (malhas e bairros do Censo 2022): download público, é o que `agente_satelite.limites` usa.
- **OpenStreetMap / Nominatim**: público. Respeite o limite de 1 requisição por segundo.
- **Overture Maps**: bucket público em S3/Azure, sem chave.
- **STAC públicos** (ex.: Earth Search da Element84 na AWS): leitura sem chave.
- **DuckDB, GeoPandas, Rasterio, Xarray, WhiteboxTools, GDAL/OGR**: bibliotecas locais.

## Ordem sugerida

1. **Claude Code + Earth Engine**: é o que o toolkit usa. Comece por aqui.
2. **GitHub**: base para automação agendada.
3. **Hugging Face**: só quando for testar modelos de deep learning (segmentação, embeddings).
4. **Planetary Computer, Copernicus, NASA Earthdata, USGS**: só se precisar de um dado que não está no catálogo do Earth Engine.

## Fontes

- [Service Accounts — Google Earth Engine](https://developers.google.com/earth-engine/guides/service_account)
- [Planetary Computer — Using Tokens for Data Access](https://planetarycomputer.microsoft.com/docs/concepts/sas/)
- [Copernicus Data Space Ecosystem](https://dataspace.copernicus.eu/) e [APIs](https://dataspace.copernicus.eu/analyse/apis)
- [USGS M2M API](https://m2m.cr.usgs.gov/) e [pedido de acesso](https://ers.cr.usgs.gov/profile/access)
- [Moondream Cloud](https://moondream.ai/blog/announcing-moondream-cloud)
