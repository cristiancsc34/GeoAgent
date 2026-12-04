"""
Limites administrativos para recorte de análises, do mais oficial ao mais
genérico. Devolve sempre ee.Geometry pronto para o Earth Engine.

Hierarquia de precisão (usar a fonte mais oficial disponível para o local):
  1. bairro_ibge(...)  — Brasil, malha oficial do Censo 2022 (IBGE). Valor
     legal/oficial. É a fonte a usar para documento formal no Brasil.
  2. limite_osm(...)   — mundo todo, polígono administrativo do OpenStreetMap.
     Bom para exploração e para países sem fonte oficial automatizada, mas é
     colaborativo: NÃO usar como prova legal.
  3. area_de_arquivo(...) — o polígono que o próprio cliente ou usuário mandou
     (KML, KMZ, shapefile, GeoJSON, GPKG). É o pedido mais comum: "a minha
     fazenda é esta aqui". O traçado é responsabilidade de quem enviou; dizer
     isso no relatório.

Onde os arquivos baixados ficam (cache): pasta dada no parâmetro `pasta_dados`,
ou na variável de ambiente GEO_DATA_DIR, ou em ./data (padrão).

IMPORTANTE (lição de 2026-07-14): OSM e IBGE divergem MUITO em bairro. Em dois
bairros de Florianópolis testados, o polígono OSM tinha 67% e 124% a mais de
área que o limite oficial do IBGE. Para qualquer número que vá a relatório,
usar bairro_ibge.
"""
import json
import os
import pathlib
import tempfile
import time
import unicodedata
import urllib.parse
import urllib.request
import zipfile

import ee
import geopandas as gpd
import shapely

# Nominatim (OSM) exige um User-Agent que identifique a aplicação.
_UA = {"User-Agent": "agente-satelite (https://github.com/cristiancsc34/GeoAgent)"}


def _pasta(pasta_dados, sub: str) -> pathlib.Path:
    """Pasta de cache: parâmetro > GEO_DATA_DIR > ./data."""
    base = pasta_dados or os.environ.get("GEO_DATA_DIR") or "data"
    p = pathlib.Path(base) / sub
    p.mkdir(parents=True, exist_ok=True)
    return p


def _norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", str(s))
                   if not unicodedata.combining(c)).lower().strip()


def _gpkg_bairros_uf(uf: str, pasta_dados=None) -> pathlib.Path:
    """Baixa (1x) e devolve o caminho do GeoPackage de bairros do Censo 2022
    para a UF (ex. 'SC'). Fonte oficial IBGE."""
    dest = _pasta(pasta_dados, "ibge") / f"{uf}_bairros_CD2022.gpkg"
    if not dest.exists():
        url = ("https://geoftp.ibge.gov.br/organizacao_do_territorio/"
               "malhas_territoriais/malhas_de_setores_censitarios__"
               f"divisoes_intramunicipais/censo_2022/bairros/gpkg/UF/{uf}/"
               f"{uf}_bairros_CD2022.gpkg")
        req = urllib.request.Request(url, headers=_UA)
        # QUEBRA: download interrompido deixa arquivo truncado; grava em .part e renomeia.
        parcial = dest.with_suffix(".part")
        with urllib.request.urlopen(req, timeout=300) as r, open(parcial, "wb") as f:
            f.write(r.read())
        parcial.replace(dest)
    return dest


def _selecionar_bairro(uf: str, municipio: str, bairro: str, pasta_dados=None):
    gdf = gpd.read_file(_gpkg_bairros_uf(uf, pasta_dados))
    sel = gdf[(gdf["NM_MUN"].apply(_norm) == _norm(municipio)) &
              (gdf["NM_BAIRRO"].apply(_norm) == _norm(bairro))]
    if len(sel) == 0:
        disp = gdf[gdf["NM_MUN"].apply(_norm) == _norm(municipio)]["NM_BAIRRO"].tolist()
        raise ValueError(f"Bairro '{bairro}' não encontrado em {municipio}/{uf}. "
                         f"Disponíveis: {sorted(disp)}")
    return sel


def bairro_ibge(uf: str, municipio: str, bairro: str, pasta_dados=None) -> ee.Geometry:
    """Limite OFICIAL de um bairro (IBGE Censo 2022). Casa nome ignorando
    acento/caixa. Levanta erro se não achar o bairro."""
    sel = _selecionar_bairro(uf, municipio, bairro, pasta_dados)
    geom = sel.to_crs("EPSG:4326").geometry.union_all()
    return ee.Geometry(json.loads(gpd.GeoSeries([geom], crs="EPSG:4326").to_json())
                       ["features"][0]["geometry"])


def bairros_ibge(uf: str, municipio: str, bairros: list, pasta_dados=None) -> ee.Geometry:
    """União de vários bairros oficiais num só recorte. Útil quando o nome
    popular de uma região abrange mais de um bairro oficial."""
    geoms = [bairro_ibge(uf, municipio, b, pasta_dados) for b in bairros]
    return ee.Geometry(ee.FeatureCollection(
        [ee.Feature(g) for g in geoms]).geometry())


def area_ha_ibge(uf: str, municipio: str, bairro: str, pasta_dados=None) -> float:
    """Área oficial do bairro em hectares, na projeção métrica CERTA para o
    local (ver crs_metrico). Não precisa de Earth Engine."""
    sel = _selecionar_bairro(uf, municipio, bairro, pasta_dados)
    return float(sel.to_crs(crs_metrico(sel)).geometry.area.sum()) / 10000


def area_ha_bairros(uf: str, municipio: str, bairros: list, pasta_dados=None) -> float:
    """Soma das áreas oficiais (ha) de vários bairros."""
    return sum(area_ha_ibge(uf, municipio, b, pasta_dados) for b in bairros)


def bairros_do_municipio(uf: str, municipio: str, pasta_dados=None) -> gpd.GeoDataFrame:
    """Todos os bairros oficiais (IBGE Censo 2022) de um município, com a área
    de cada um em hectares, do maior para o menor. Não precisa de Earth Engine.

    Colunas: NM_BAIRRO, NM_DIST (distrito), area_ha, geometry (CRS original
    do IBGE, SIRGAS 2000 geográfico).

    ATENÇÃO: a malha de bairros do IBGE só cobre o território que a prefeitura
    definiu como bairro. O resto (por exemplo áreas rurais ou de preservação)
    fica de fora, então a soma dos bairros pode ser bem menor que a área do
    município. Medido em 2026-12-04: os 91 bairros de Florianópolis somam
    17.672 ha, só 26% dos 67.531 ha do município (malha municipal IBGE 2022;
    o IBGE declara 674,844 km², diferença de 0,07%).
    """
    gdf = gpd.read_file(_gpkg_bairros_uf(uf, pasta_dados))
    sel = gdf[gdf["NM_MUN"].apply(_norm) == _norm(municipio)]
    if len(sel) == 0:
        # QUEBRA: o IBGE só publica bairros de municípios com bairros oficiais definidos.
        exemplos = sorted(gdf["NM_MUN"].unique())[:10]
        raise ValueError(f"Município '{municipio}' não tem bairros na malha do IBGE para {uf}. "
                         f"{gdf['NM_MUN'].nunique()} municípios disponíveis, por exemplo: {exemplos}")
    sel = sel[["NM_BAIRRO", "NM_DIST", "geometry"]].copy()
    sel["area_ha"] = sel.to_crs(crs_metrico(sel)).geometry.area / 10000
    return sel.sort_values("area_ha", ascending=False).reset_index(drop=True)


def limite_osm(consulta: str, cache_slug: str | None = None, pasta_dados=None) -> ee.Geometry:
    """Polígono administrativo via OSM/Nominatim (mundial, NÃO oficial).
    Respeita a política de uso do Nominatim: User-Agent próprio, cache local e
    pausa entre consultas."""
    slug = cache_slug or _norm(consulta).split(",")[0].replace(" ", "-")
    cache = _pasta(pasta_dados, "osm") / f"{slug}.geojson"
    if cache.exists():
        gj = json.loads(cache.read_text(encoding="utf-8"))
    else:
        url = ("https://nominatim.openstreetmap.org/search?" +
               urllib.parse.urlencode({"q": consulta, "format": "json",
                                       "polygon_geojson": 1, "limit": 5}))
        with urllib.request.urlopen(urllib.request.Request(url, headers=_UA),
                                    timeout=30) as r:
            res = json.load(r)
        cand = [x for x in res if x.get("class") == "boundary"
                and x.get("geojson", {}).get("type") in ("Polygon", "MultiPolygon")]
        if not cand:
            raise RuntimeError(f"Sem polígono administrativo OSM para: {consulta}")
        gj = cand[0]["geojson"]
        cache.write_text(json.dumps(gj), encoding="utf-8")
        time.sleep(1.2)
    return ee.Geometry(gj)


# ---------------------------------------------------------------------------
# Projeção métrica correta para medir área
# ---------------------------------------------------------------------------
# Bug corrigido em 06/10/2026: a área era sempre reprojetada para EPSG:31982
# (UTM 22S), que só vale para a faixa SC/PR/SP. Rodar em MT, AM, PA ou BA
# devolvia área ERRADA, sem exceção e sem aviso. Agora a zona vem da longitude,
# e polígono largo demais para uma zona UTM usa projeção equivalente.

def crs_metrico(gdf):
    """Projeção métrica adequada para medir a área DESTE polígono.

    UTM quando cabe numa zona; projeção equivalente de Lambert (preserva área)
    centrada no polígono quando ele é largo demais. No Brasil prefere SIRGAS
    2000, que é o datum oficial do IBGE."""
    oeste, sul, leste, norte = gdf.to_crs("EPSG:4326").total_bounds
    lon = (oeste + leste) / 2.0
    lat = (sul + norte) / 2.0

    if (leste - oeste) > 3.0 or (norte - sul) > 6.0:
        # QUEBRA: polígono largo — UTM distorceria. Lambert equivalente no centro.
        return f"+proj=laea +lat_0={lat:.4f} +lon_0={lon:.4f} +datum=WGS84 +units=m +no_defs"

    zona = int((lon + 180) // 6) + 1
    if -74.0 <= lon <= -28.0:                   # faixa do Brasil -> SIRGAS 2000
        epsg = (31960 + zona) if lat < 0 else (31954 + zona)
        if 31965 <= epsg <= 31985:
            return f"EPSG:{epsg}"
    return f"EPSG:{(32700 if lat < 0 else 32600) + zona}"   # WGS84 UTM


# ---------------------------------------------------------------------------
# Área enviada pelo cliente/usuário
# ---------------------------------------------------------------------------

_EXT_OK = {".kml", ".kmz", ".shp", ".zip", ".geojson", ".json", ".gpkg"}
LIMITE_VERTICES = 8000      # acima disso o Earth Engine recusa a requisição


def _ler_arquivo(caminho):
    ext = caminho.suffix.lower()
    if ext == ".kmz":
        with zipfile.ZipFile(caminho) as z:
            kmls = [n for n in z.namelist() if n.lower().endswith(".kml")]
            if not kmls:
                raise RuntimeError(f"KMZ sem .kml dentro: {caminho.name}")
            destino = pathlib.Path(tempfile.mkdtemp())
            z.extract(kmls[0], destino)
            return gpd.read_file(destino / kmls[0])
    if ext == ".zip":
        # shapefile zipado — o formato que mais chega por e-mail
        return gpd.read_file(f"zip://{caminho}")
    return gpd.read_file(caminho)


def area_de_arquivo(caminho, simplificar_m=None):
    """Lê a área enviada (KML, KMZ, shapefile etc.) e devolve ee.Geometry
    pronto para o GEE.

    Aceita .kml, .kmz, .shp, .zip (shapefile zipado), .geojson, .json e .gpkg.
    Junta todas as feições do arquivo num polígono só.

    Traçado com vértices demais é simplificado, porque o Earth Engine recusa
    geometria grande demais. A simplificação aparece na saída.

    ATENÇÃO para relatório: o traçado é responsabilidade de quem enviou, não
    é limite oficial. Se o número for a documento formal, confrontar com a
    matrícula ou com o CAR, e dizer isso por escrito."""
    caminho = pathlib.Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    if caminho.suffix.lower() not in _EXT_OK:
        raise ValueError(f"Formato não suportado: {caminho.suffix}. "
                         f"Aceito: {', '.join(sorted(_EXT_OK))}")

    gdf = _ler_arquivo(caminho)
    if gdf.empty:
        raise RuntimeError(f"Arquivo sem feição nenhuma: {caminho.name}")
    if gdf.crs is None:
        # QUEBRA: shapefile sem .prj. Assume WGS84, que é o caso quase sempre.
        print(f"  AVISO: {caminho.name} não declara projeção — assumindo WGS84 (EPSG:4326). "
              "Confirmar com quem enviou.")
        gdf = gdf.set_crs("EPSG:4326")

    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
    if gdf.empty:
        raise RuntimeError(f"Todas as feições de {caminho.name} estão vazias")

    tipos = set(gdf.geom_type)
    if not (tipos & {"Polygon", "MultiPolygon"}):
        raise RuntimeError(f"{caminho.name} tem {sorted(tipos)}, não polígono. Para medir área é "
                           "preciso polígono fechado.")

    metrico = crs_metrico(gdf)
    ha = float(gdf.to_crs(metrico).geometry.area.sum()) / 10000.0

    uniao = gdf.to_crs("EPSG:4326").geometry.union_all()
    # QUEBRA: KML e KMZ sempre gravam altitude (coordenada Z), e o Earth Engine
    # recusa geometria 3D com "Invalid GeoJSON geometry". Achatar para 2D.
    if shapely.has_z(uniao):
        uniao = shapely.force_2d(uniao)
    n = int(shapely.get_num_coordinates(uniao))
    if simplificar_m is None and n > LIMITE_VERTICES:
        simplificar_m = 10.0
    if simplificar_m:
        g = gpd.GeoSeries([uniao], crs="EPSG:4326").to_crs(metrico)
        uniao = g.simplify(simplificar_m).to_crs("EPSG:4326").iloc[0]
        n2 = int(shapely.get_num_coordinates(uniao))
        print(f"  Simplificado a {simplificar_m:.0f} m: {n} -> {n2} vértices")
        n = n2

    print(f"  {caminho.name}: {len(gdf)} feição(ões), {ha:,.2f} ha, {n} vértices, medido em {metrico}")
    gj = json.loads(gpd.GeoSeries([uniao], crs="EPSG:4326").to_json())
    return ee.Geometry(gj["features"][0]["geometry"])


def area_ha_arquivo(caminho):
    """Hectares do polígono enviado, na projeção métrica certa. Não precisa
    de Earth Engine."""
    gdf = _ler_arquivo(pathlib.Path(caminho))
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    return float(gdf.to_crs(crs_metrico(gdf)).geometry.area.sum()) / 10000.0
