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
