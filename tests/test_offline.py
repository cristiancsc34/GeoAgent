"""Testes que rodam sem internet e sem credencial do Earth Engine."""
import json

import geopandas as gpd
import pytest
from shapely.geometry import box

from agente_satelite import gee_helpers
from agente_satelite.limites import area_ha_arquivo, crs_metrico


def _gdf(oeste, sul, leste, norte):
    return gpd.GeoDataFrame(geometry=[box(oeste, sul, leste, norte)], crs="EPSG:4326")


def test_crs_metrico_florianopolis_usa_sirgas_utm_22s():
    assert crs_metrico(_gdf(-48.6, -27.7, -48.4, -27.4)) == "EPSG:31982"


def test_crs_metrico_manaus_usa_sirgas_utm_20s():
    # centro em -60,2: zona 20 (a zona 21 começa exatamente em -60,0)
    assert crs_metrico(_gdf(-60.3, -3.2, -60.1, -3.0)) == "EPSG:31980"


def test_crs_metrico_fora_do_brasil_usa_wgs84_utm():
    # Lisboa, hemisfério norte, zona 29
    assert crs_metrico(_gdf(-9.2, 38.7, -9.1, 38.8)) == "EPSG:32629"


def test_crs_metrico_poligono_largo_usa_lambert_equivalente():
    assert crs_metrico(_gdf(-60.0, -20.0, -50.0, -10.0)).startswith("+proj=laea")


def test_area_ha_arquivo_quadrado_de_1km(tmp_path):
    # Quadrado de ~1 km x 1 km em UTM 22S, convertido para lon/lat.
    utm = gpd.GeoDataFrame(geometry=[box(740000, 6940000, 741000, 6941000)], crs="EPSG:31982")
    arquivo = tmp_path / "quadrado.geojson"
    arquivo.write_text(utm.to_crs("EPSG:4326").to_json(), encoding="utf-8")
    assert area_ha_arquivo(arquivo) == pytest.approx(100.0, rel=1e-3)


def test_area_ha_arquivo_sem_crs_assume_wgs84(tmp_path):
    gj = {"type": "FeatureCollection", "features": [{
        "type": "Feature", "properties": {},
        "geometry": {"type": "Polygon", "coordinates": [[
            [-48.50, -27.60], [-48.49, -27.60], [-48.49, -27.59], [-48.50, -27.59], [-48.50, -27.60]]]},
    }]}
    arquivo = tmp_path / "sem_crs.geojson"
    arquivo.write_text(json.dumps(gj), encoding="utf-8")
    # ~0,01° x 0,01° nessa latitude ≈ 0,99 km x 1,11 km ≈ 109 ha
    assert 100 < area_ha_arquivo(arquivo) < 120


def _sem_ambiente(monkeypatch, caminhos_padrao):
    monkeypatch.delenv("EE_KEY_PATH", raising=False)
    monkeypatch.delenv("EE_PROJECT", raising=False)
    monkeypatch.setattr(gee_helpers, "_inicializado", False)
    monkeypatch.setattr(gee_helpers, "CAMINHOS_PADRAO_CHAVE", caminhos_padrao)


def test_conectar_sem_configuracao_da_erro_claro(monkeypatch, tmp_path):
    _sem_ambiente(monkeypatch, [tmp_path / ".secrets" / "ee-key.json"])  # não existe
    with pytest.raises(gee_helpers.ConfiguracaoAusente, match=r"\.secrets/ee-key\.json"):
        gee_helpers.conectar()


def test_chave_no_caminho_padrao_e_projeto_lido_da_chave(monkeypatch, tmp_path):
    # JSON falso, só com o campo que o código lê; não é uma chave real.
    chave = tmp_path / ".secrets" / "ee-key.json"
    chave.parent.mkdir()
    chave.write_text(json.dumps({"project_id": "projeto-da-chave"}), encoding="utf-8")
    _sem_ambiente(monkeypatch, [chave])
    assert gee_helpers._ler_configuracao(None, None) == ("projeto-da-chave", str(chave))


def test_ee_project_tem_prioridade_sobre_a_chave(monkeypatch, tmp_path):
    chave = tmp_path / "ee-key.json"
    chave.write_text(json.dumps({"project_id": "projeto-da-chave"}), encoding="utf-8")
    _sem_ambiente(monkeypatch, [])
    monkeypatch.setenv("EE_KEY_PATH", str(chave))
    monkeypatch.setenv("EE_PROJECT", "projeto-do-ambiente")
    assert gee_helpers._ler_configuracao(None, None)[0] == "projeto-do-ambiente"


def test_conectar_com_chave_inexistente_da_erro_claro(monkeypatch, tmp_path):
    monkeypatch.setenv("EE_KEY_PATH", str(tmp_path / "nao-existe.json"))
    monkeypatch.setenv("EE_PROJECT", "projeto-teste")
    monkeypatch.setattr(gee_helpers, "_inicializado", False)
    with pytest.raises(gee_helpers.ConfiguracaoAusente, match="não existe"):
        gee_helpers.conectar()


# --- Bairros oficiais (IBGE), sem download: GeoPackage minúsculo criado no teste ---

@pytest.fixture
def gpkg_falso(tmp_path, monkeypatch):
    from agente_satelite import limites
    quadrado = lambda x, lado: box(740000 + x, 6940000, 740000 + x + lado, 6940000 + lado)
    utm = gpd.GeoDataFrame({
        "NM_MUN": ["Florianópolis", "Florianópolis", "São José"],
        "NM_DIST": ["Florianópolis", "Ingleses", "São José"],
        "NM_BAIRRO": ["Centro", "Ingleses Norte", "Kobrasol"],
    }, geometry=[quadrado(0, 1000), quadrado(5000, 2000), quadrado(20000, 1000)], crs="EPSG:31982")
    caminho = tmp_path / "SC_bairros_CD2022.gpkg"
    utm.to_crs("EPSG:4674").to_file(caminho, driver="GPKG")  # mesmo CRS do arquivo real do IBGE
    monkeypatch.setattr(limites, "_gpkg_bairros_uf", lambda uf, pasta_dados=None: caminho)
    return limites


def test_bairros_do_municipio_area_ordem_e_nome_sem_acento(gpkg_falso):
    tabela = gpkg_falso.bairros_do_municipio("SC", "florianopolis")
    assert tabela["NM_BAIRRO"].tolist() == ["Ingleses Norte", "Centro"]   # maior primeiro
    assert tabela["area_ha"].tolist() == pytest.approx([400.0, 100.0], rel=1e-3)


def test_bairros_de_municipio_sem_malha_da_erro_claro(gpkg_falso):
    with pytest.raises(ValueError, match="não tem bairros na malha do IBGE"):
        gpkg_falso.bairros_do_municipio("SC", "Palhoça")


def test_bairro_inexistente_lista_os_disponiveis(gpkg_falso):
    with pytest.raises(ValueError, match="Centro"):
        gpkg_falso.area_ha_ibge("SC", "Florianópolis", "Bairro Que Não Existe")


# --- Correções da auditoria de 2026-12-04 ---

def test_crs_metrico_norte_do_equador_nao_cai_no_hemisferio_sul():
    # Arquipélago de São Pedro e São Paulo (Brasil, 0,9° N, zona 26): não existe
    # SIRGAS 2000 / UTM 26N, então vale WGS 84 / UTM 26N.
    assert crs_metrico(_gdf(-29.36, 0.91, -29.34, 0.93)) == "EPSG:32626"
    # Roraima (2,8° N, zona 20): SIRGAS 2000 / UTM 20N.
    assert crs_metrico(_gdf(-60.71, 2.79, -60.69, 2.81)) == "EPSG:31974"
    # Groenlândia (70° N, lon -40): nunca um código do hemisfério sul.
    assert crs_metrico(_gdf(-40.01, 69.99, -39.99, 70.01)) == "EPSG:32624"


def test_area_geodesica_corrige_o_fator_de_escala_da_utm():
    # Quadrado de 1000 m x 1000 m medido NA GRADE UTM, no meridiano central da
    # zona 22S (x = 500000), onde a UTM encolhe tudo pelo fator 0,9996. A área
    # real no terreno é 100 / 0,9996² = 100,08 ha, não 100.
    from agente_satelite.limites import area_ha_geodesica
    utm = gpd.GeoDataFrame(geometry=[box(500000, 6940000, 501000, 6941000)], crs="EPSG:31982")
    assert area_ha_geodesica(utm) == pytest.approx(100 / 0.9996**2, rel=1e-4)


def test_area_geodesica_desconta_buraco_e_conta_sobreposicao_uma_vez():
    from agente_satelite.limites import area_ha_geodesica
    utm = lambda geoms: gpd.GeoDataFrame(geometry=geoms, crs="EPSG:31982")
    cheio = area_ha_geodesica(utm([box(740000, 6940000, 742000, 6942000)]))           # ~400 ha
    com_buraco = area_ha_geodesica(utm([box(740000, 6940000, 742000, 6942000).difference(
        box(740500, 6940500, 741500, 6941500))]))                                     # ~300 ha
    duplicado = area_ha_geodesica(utm([box(740000, 6940000, 742000, 6942000)] * 2))   # o mesmo polígono 2x
    assert com_buraco == pytest.approx(cheio * 0.75, rel=1e-4)
    assert duplicado == pytest.approx(cheio, rel=1e-9)


_KML_DUAS_PASTAS = """<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2"><Document>
<Folder><name>Gleba A</name><Placemark><Polygon><outerBoundaryIs><LinearRing><coordinates>
-48.50,-27.60,0 -48.49,-27.60,0 -48.49,-27.59,0 -48.50,-27.59,0 -48.50,-27.60,0
</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark></Folder>
<Folder><name>Gleba B</name><Placemark><Polygon><outerBoundaryIs><LinearRing><coordinates>
-48.40,-27.60,0 -48.39,-27.60,0 -48.39,-27.59,0 -48.40,-27.59,0 -48.40,-27.60,0
</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark></Folder>
</Document></kml>"""


def test_kml_com_duas_pastas_soma_as_duas(tmp_path):
    # Google Earth grava cada pasta como uma camada. Antes, só a primeira era lida.
    arquivo = tmp_path / "duas_glebas.kml"
    arquivo.write_text(_KML_DUAS_PASTAS, encoding="utf-8")
    assert area_ha_arquivo(arquivo) == pytest.approx(2 * 109.4, rel=0.01)


def test_kmz_com_duas_pastas_soma_as_duas(tmp_path):
    import zipfile
    arquivo = tmp_path / "duas_glebas.kmz"
    with zipfile.ZipFile(arquivo, "w") as z:
        z.writestr("doc.kml", _KML_DUAS_PASTAS)
    assert area_ha_arquivo(arquivo) == pytest.approx(2 * 109.4, rel=0.01)


def test_uf_em_minusculas_usa_o_arquivo_em_maiusculas(tmp_path):
    from agente_satelite import limites
    (tmp_path / "ibge").mkdir()
    existente = tmp_path / "ibge" / "SC_bairros_CD2022.gpkg"
    existente.write_bytes(b"")   # já baixado: a função não vai à internet
    assert limites._gpkg_bairros_uf("sc", tmp_path) == existente
    with pytest.raises(ValueError, match="UF inválida"):
        limites._gpkg_bairros_uf("Santa Catarina", tmp_path)


def test_cache_osm_separa_bairros_de_mesmo_nome_em_cidades_diferentes(tmp_path, monkeypatch):
    from agente_satelite import limites
    vistos = []
    monkeypatch.setattr(limites.ee, "Geometry", lambda gj: gj)
    class _Resp:
        """Resposta falsa do Nominatim (sem internet)."""
        def __init__(self, corpo):
            self.corpo = corpo

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, *a):
            return self.corpo

    for cidade, x in [("Florianópolis", 0), ("São Paulo", 10)]:
        quadrado = {"type": "Polygon", "coordinates": [[[x, 0], [x + 1, 0], [x + 1, 1], [x, 0]]]}
        corpo = json.dumps([{"class": "boundary", "geojson": quadrado}]).encode()
        monkeypatch.setattr(limites.urllib.request, "urlopen", lambda *a, _c=corpo, **k: _Resp(_c))
        monkeypatch.setattr(limites.time, "sleep", lambda s: None)
        vistos.append(limites.limite_osm(f"Centro, {cidade}", pasta_dados=tmp_path))
    assert vistos[0] != vistos[1]
    assert len(list((tmp_path / "osm").glob("*.geojson"))) == 2


# --- Segunda rodada da auditoria (2026-12-04) ---

_KML_PINO_E_GLEBAS = _KML_DUAS_PASTAS.replace("<Document>", """<Document>
<Folder><name>Pinos</name><Placemark><Point><coordinates>-48.40,-27.50,0</coordinates></Point></Placemark></Folder>""")


def test_pino_do_google_earth_fica_fora_do_recorte(tmp_path, monkeypatch):
    from agente_satelite import limites
    monkeypatch.setattr(limites.ee, "Geometry", lambda gj: gj)
    arquivo = tmp_path / "glebas_com_pino.kml"
    arquivo.write_text(_KML_PINO_E_GLEBAS, encoding="utf-8")
    recorte = limites.area_de_arquivo(arquivo)
    assert recorte["type"] in ("Polygon", "MultiPolygon")   # sem o ponto
    assert area_ha_arquivo(arquivo) == pytest.approx(2 * 109.4, rel=0.01)


def test_gpkg_com_duas_camadas_soma_as_duas(tmp_path):
    arquivo = tmp_path / "duas_camadas.gpkg"
    for nome, x in [("gleba_a", -48.50), ("gleba_b", -48.40)]:
        _gdf(x, -27.60, x + 0.01, -27.59).to_file(arquivo, layer=nome, driver="GPKG")
    assert area_ha_arquivo(arquivo) == pytest.approx(2 * 109.4, rel=0.01)


def test_kmz_com_varios_kml_le_o_principal_e_avisa(tmp_path, capsys):
    import zipfile
    arquivo = tmp_path / "varios.kmz"
    um = _KML_DUAS_PASTAS.split("<Folder><name>Gleba B")[0] + "</Document></kml>"
    with zipfile.ZipFile(arquivo, "w") as z:
        z.writestr("doc.kml", um)
        z.writestr("extra.kml", um)
    assert area_ha_arquivo(arquivo) == pytest.approx(109.4, rel=0.01)
    assert "extra.kml" in capsys.readouterr().out


def test_area_geodesica_poligono_que_cruza_o_antimeridiano():
    # Uma célula de 1° x 1° atravessando ±180° tem a mesma área que a célula
    # igual centrada em 0°. Antes saía com sinal trocado.
    from shapely.geometry import Polygon

    from agente_satelite.limites import area_ha_geodesica
    cruzando = gpd.GeoSeries([Polygon([(179.5, -17), (-179.5, -17), (-179.5, -16), (179.5, -16)])], crs="EPSG:4326")
    referencia = gpd.GeoSeries([box(-0.5, -17, 0.5, -16)], crs="EPSG:4326")
    assert area_ha_geodesica(cruzando) == pytest.approx(area_ha_geodesica(referencia), rel=1e-6)


def test_uf_inexistente_falha_sem_ir_a_internet(tmp_path, monkeypatch):
    from agente_satelite import limites

    def proibido(*a, **k):
        raise AssertionError("não devia baixar nada")

    monkeypatch.setattr(limites.urllib.request, "urlopen", proibido)
    for errada in ["XX", "SÇ", "S C", ""]:
        with pytest.raises(ValueError, match="UF inválida"):
            limites._gpkg_bairros_uf(errada, tmp_path)


def test_nome_do_arquivo_de_cache_osm_e_seguro(tmp_path, monkeypatch):
    from agente_satelite import limites
    quadrado = {"type": "Polygon", "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 0]]]}
    corpo = json.dumps([{"class": "boundary", "geojson": quadrado}]).encode()

    class _Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, *a):
            return corpo

    monkeypatch.setattr(limites.urllib.request, "urlopen", lambda *a, **k: _Resp())
    monkeypatch.setattr(limites.time, "sleep", lambda s: None)
    monkeypatch.setattr(limites.ee, "Geometry", lambda gj: gj)
    for consulta in ["Rio/Niterói, RJ", "../../fora, BR", "Saint-Denis: Réunion?", "x" * 300]:
        limites.limite_osm(consulta, pasta_dados=tmp_path)
    arquivos = list((tmp_path / "osm").iterdir())
    assert len(arquivos) == 4                                    # tudo dentro da pasta de cache
    assert all(len(a.name) < 80 for a in arquivos)
    assert all(not set(a.stem) - set("abcdefghijklmnopqrstuvwxyz0123456789-") for a in arquivos)
