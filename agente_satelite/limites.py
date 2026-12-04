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

Área: sempre GEODÉSICA, isto é, calculada sobre o elipsoide GRS80 (o do
SIRGAS 2000), sem passar por projeção nenhuma. Toda projeção plana distorce
área; a UTM, de -0,08% a +0,19% dentro da zona. Medido em 2026-12-04: a malha
municipal de Florianópolis dá 67.484,3 ha pela área geodésica e 67.531,2 ha
pela UTM 22S; o IBGE declara 67.484,4 ha.

Onde os arquivos baixados ficam (cache): pasta dada no parâmetro `pasta_dados`,
ou na variável de ambiente GEO_DATA_DIR, ou em ./data (padrão).

IMPORTANTE (lição de 2026-07-14): OSM e IBGE divergem MUITO em bairro. Em dois
bairros de Florianópolis testados, o polígono OSM tinha 67% e 124% a mais de
área que o limite oficial do IBGE. Para qualquer número que vá a relatório,
usar bairro_ibge.
"""
import hashlib
import json
import os
import pathlib
import re
import tempfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zipfile

import ee
import geopandas as gpd
import pandas as pd
import pyogrio
import shapely
from pyproj import Geod

# Nominatim (OSM) exige um User-Agent que identifique a aplicação.
_UA = {"User-Agent": "agente-satelite (https://github.com/cristiancsc34/GeoAgent)"}


# Elipsoide GRS80: o do SIRGAS 2000. A diferença para o do WGS 84 não muda a
# área em nenhuma casa decimal que importe.
_GEOD = Geod(ellps="GRS80")


def _m2_anel(anel) -> float:
    lon, lat = anel.coords.xy
    return abs(_GEOD.polygon_area_perimeter(lon, lat)[0])


def _m2_geodesica(geom) -> float:
    """Área em m² de uma geometria em graus (lon/lat), medida no elipsoide.
    Partes que não são polígono (linha, ponto) não têm área."""
    total = 0.0
    for parte in shapely.get_parts(geom):
        if parte.geom_type == "Polygon":
            # Cada anel em valor absoluto: não depende do sentido em que foi
            # desenhado, nem quebra em polígono que cruza o antimeridiano (±180°).
            total += _m2_anel(parte.exterior) - sum(_m2_anel(b) for b in parte.interiors)
        elif parte.geom_type in ("MultiPolygon", "GeometryCollection"):
            total += _m2_geodesica(parte)
    return total


def area_ha_geodesica(dados) -> float:
    """Área total em hectares de um GeoDataFrame/GeoSeries (qualquer CRS),
    medida no elipsoide, sem projeção. Feições sobrepostas contam uma vez só.
    Não precisa de Earth Engine."""
    if dados.crs is None:
        raise ValueError("Geometria sem CRS: defina com .set_crs(...) antes de medir área.")
    uniao = dados.to_crs("EPSG:4326").geometry.union_all()
    return _m2_geodesica(uniao) / 10000.0


def _ha_por_feicao(gdf) -> pd.Series:
    """Hectares de cada feição, no elipsoide."""
    return gdf.to_crs("EPSG:4326").geometry.apply(_m2_geodesica) / 10000.0


# As 27 unidades da federação, como o IBGE nomeia as pastas.
UFS = frozenset({
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA",
    "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO",
})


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
    para a UF (ex. 'SC' ou 'sc'). Fonte oficial IBGE."""
    uf = str(uf).strip().upper()
    if uf not in UFS:
        raise ValueError(f"UF inválida: '{uf}'. Use a sigla de uma das 27 UFs, por exemplo 'SC'.")
    dest = _pasta(pasta_dados, "ibge") / f"{uf}_bairros_CD2022.gpkg"
    if not dest.exists():
        url = ("https://geoftp.ibge.gov.br/organizacao_do_territorio/"
               "malhas_territoriais/malhas_de_setores_censitarios__"
               f"divisoes_intramunicipais/censo_2022/bairros/gpkg/UF/{uf}/"
               f"{uf}_bairros_CD2022.gpkg")
        req = urllib.request.Request(url, headers=_UA)
        # QUEBRA: download interrompido deixa arquivo truncado; grava em .part e renomeia.
        parcial = dest.with_suffix(".part")
        try:
            with urllib.request.urlopen(req, timeout=300) as r, open(parcial, "wb") as f:
                f.write(r.read())
        except urllib.error.HTTPError as erro:
            parcial.unlink(missing_ok=True)
            if erro.code == 404:
                raise ValueError(f"O IBGE não tem arquivo de bairros para a UF '{uf}'.") from erro
            raise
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
    """Área oficial do bairro em hectares, geodésica (no elipsoide). Não
    precisa de Earth Engine."""
    return area_ha_geodesica(_selecionar_bairro(uf, municipio, bairro, pasta_dados))


def area_ha_bairros(uf: str, municipio: str, bairros: list, pasta_dados=None) -> float:
    """Soma das áreas oficiais (ha) de vários bairros. Bairros oficiais não se
    sobrepõem, então somar é o mesmo que medir a união."""
    return sum(area_ha_ibge(uf, municipio, b, pasta_dados) for b in bairros)


def bairros_do_municipio(uf: str, municipio: str, pasta_dados=None) -> gpd.GeoDataFrame:
    """Todos os bairros oficiais (IBGE Censo 2022) de um município, com a área
    de cada um em hectares (geodésica), do maior para o menor. Não precisa de
    Earth Engine.

    Colunas: NM_BAIRRO, NM_DIST (distrito), area_ha, geometry (CRS original
    do IBGE, SIRGAS 2000 geográfico).

    ATENÇÃO: a malha de bairros do IBGE só cobre o território que a prefeitura
    definiu como bairro. O resto (por exemplo áreas rurais ou de preservação)
    fica de fora, então a soma dos bairros pode ser bem menor que a área do
    município. Medido em 2026-12-04: os 91 bairros de Florianópolis somam
    17.659,8 ha, só 26% dos 67.484,3 ha do município (malha municipal IBGE 2022;
    o IBGE declara 674,844 km²).
    """
    gdf = gpd.read_file(_gpkg_bairros_uf(uf, pasta_dados))
    sel = gdf[gdf["NM_MUN"].apply(_norm) == _norm(municipio)]
    if len(sel) == 0:
        # QUEBRA: o IBGE só publica bairros de municípios com bairros oficiais definidos.
        exemplos = sorted(gdf["NM_MUN"].unique())[:10]
        raise ValueError(f"Município '{municipio}' não tem bairros na malha do IBGE para {uf}. "
                         f"{gdf['NM_MUN'].nunique()} municípios disponíveis, por exemplo: {exemplos}")
    sel = sel[["NM_BAIRRO", "NM_DIST", "geometry"]].copy()
    sel["area_ha"] = _ha_por_feicao(sel)
    return sel.sort_values("area_ha", ascending=False).reset_index(drop=True)


def limite_osm(consulta: str, cache_slug: str | None = None, pasta_dados=None) -> ee.Geometry:
    """Polígono administrativo via OSM/Nominatim (mundial, NÃO oficial).
    Respeita a política de uso do Nominatim: User-Agent próprio, cache local e
    pausa entre consultas."""
    # O nome do cache leva um resumo (hash) da consulta inteira: "Centro, Florianópolis"
    # e "Centro, São Paulo" não podem cair no mesmo arquivo.
    resumo = hashlib.sha1(_norm(consulta).encode("utf-8")).hexdigest()[:10]
    legivel = cache_slug or _norm(consulta).split(",")[0]
    # Só letras e números no nome do arquivo: barra, "..", ":" e "?" quebram o
    # caminho (ou saem da pasta de cache) e são proibidos no Windows.
    legivel = re.sub(r"[^a-z0-9]+", "-", _norm(legivel)).strip("-")[:50] or "consulta"
    slug = legivel if cache_slug else f"{legivel}-{resumo}"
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
    """Projeção métrica (em metros) adequada para ESTE polígono: para operações
    em metros, como simplificar traçado, buffer e distância. A área o kit mede
    no elipsoide (area_ha_geodesica), que não tem a distorção de projeção.

    UTM quando cabe numa zona; projeção equivalente de Lambert centrada no
    polígono quando ele é largo demais. No Brasil prefere SIRGAS 2000, que é o
    datum oficial do IBGE."""
    oeste, sul, leste, norte = gdf.to_crs("EPSG:4326").total_bounds
    lon = (oeste + leste) / 2.0
    lat = (sul + norte) / 2.0

    if (leste - oeste) > 3.0 or (norte - sul) > 6.0:
        # QUEBRA: polígono largo — UTM distorceria. Lambert equivalente no centro.
        return f"+proj=laea +lat_0={lat:.4f} +lon_0={lon:.4f} +datum=WGS84 +units=m +no_defs"

    zona = int((lon + 180) // 6) + 1
    if -74.0 <= lon <= -28.0:                   # faixa do Brasil -> SIRGAS 2000
        # O EPSG só tem SIRGAS 2000 / UTM nas zonas 11N-22N (31965-31976) e
        # 17S-25S (31977-31985). Fora delas, WGS 84 / UTM, que dá o mesmo número.
        # (Bug corrigido em 2026-12-04: ao norte do equador, as zonas 23-26 caíam
        # em códigos do hemisfério sul.)
        if lat < 0 and 17 <= zona <= 25:
            return f"EPSG:{31960 + zona}"
        if lat >= 0 and 11 <= zona <= 22:
            return f"EPSG:{31954 + zona}"
    return f"EPSG:{(32700 if lat < 0 else 32600) + zona}"   # WGS84 UTM


# ---------------------------------------------------------------------------
# Área enviada pelo cliente/usuário
# ---------------------------------------------------------------------------

_EXT_OK = {".kml", ".kmz", ".shp", ".zip", ".geojson", ".json", ".gpkg"}
LIMITE_VERTICES = 8000      # acima disso o Earth Engine recusa a requisição


def _ler_todas_as_camadas(fonte):
    """Lê todas as camadas de um KML ou GPKG. No Google Earth, cada pasta
    (Folder) vira uma camada; ler só a primeira perderia o resto da área sem
    aviso."""
    camadas = [c[0] for c in pyogrio.list_layers(fonte)]
    if len(camadas) <= 1:
        return gpd.read_file(fonte)
    partes = [gpd.read_file(fonte, layer=c) for c in camadas]
    partes = [p for p in partes if not p.empty]
    if not partes:
        return gpd.read_file(fonte, layer=camadas[0])
    crs = next((p.crs for p in partes if p.crs is not None), None)
    if crs is not None:
        partes = [p.set_crs(crs) if p.crs is None else p.to_crs(crs) for p in partes]
    print(f"  {len(camadas)} camadas lidas e juntadas: {', '.join(map(str, camadas))}")
    return gpd.GeoDataFrame(pd.concat(partes, ignore_index=True), crs=crs)


def _ler_arquivo(caminho):
    ext = caminho.suffix.lower()
    if ext == ".kmz":
        with zipfile.ZipFile(caminho) as z:
            kmls = [n for n in z.namelist() if n.lower().endswith(".kml")]
            if not kmls:
                raise RuntimeError(f"KMZ sem .kml dentro: {caminho.name}")
            if len(kmls) > 1:
                # QUEBRA: pelo formato KMZ, só o primeiro .kml é o documento principal;
                # os outros costumam ser referenciados por ele. Avisar, não juntar.
                print(f"  AVISO: {caminho.name} tem {len(kmls)} arquivos .kml; lendo só "
                      f"{kmls[0]}. Ignorados: {', '.join(kmls[1:])}. Confirmar com quem enviou.")
            with tempfile.TemporaryDirectory() as destino:
                z.extract(kmls[0], destino)
                # read_file carrega tudo na memória: dá para apagar a pasta depois.
                return _ler_todas_as_camadas(pathlib.Path(destino) / kmls[0])
    if ext in (".kml", ".gpkg"):
        return _ler_todas_as_camadas(caminho)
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
    # Pinos e linhas (comuns em KML do Google Earth) não são área: ficam fora do
    # recorte enviado ao Earth Engine.
    ignorados = int((~gdf.geom_type.isin(["Polygon", "MultiPolygon"])).sum())
    if ignorados:
        print(f"  {ignorados} feição(ões) que não são polígono (pino, linha) ficaram de fora.")
    gdf = gdf[gdf.geom_type.isin(["Polygon", "MultiPolygon"])]

    metrico = crs_metrico(gdf)     # só para simplificar em metros
    ha = area_ha_geodesica(gdf)    # sobreposições contam uma vez só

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

    print(f"  {caminho.name}: {len(gdf)} feição(ões), {ha:,.2f} ha (geodésica), {n} vértices")
    gj = json.loads(gpd.GeoSeries([uniao], crs="EPSG:4326").to_json())
    return ee.Geometry(gj["features"][0]["geometry"])


def area_ha_arquivo(caminho):
    """Hectares do polígono enviado (todas as feições, sobreposições contadas
    uma vez), medidos no elipsoide. Não precisa de Earth Engine."""
    gdf = _ler_arquivo(pathlib.Path(caminho))
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
    return area_ha_geodesica(gdf[gdf.geom_type.isin(["Polygon", "MultiPolygon"])])
