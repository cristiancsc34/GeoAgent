"""
Relatórios visuais (mapa HTML interativo + PNG estático) a partir de camadas do
Earth Engine.

Instalação do pacote: na raiz do repositório, `pip install -e .`

Uso típico:

    from agente_satelite.gee_helpers import conectar
    from agente_satelite.relatorio_mapa import (
        criar_mapa, camada_ee, pontos, salvar_html, salvar_png)

    conectar()
    m = criar_mapa(centro=[-27.60, -48.50], zoom=11)
    camada_ee(m, imagem_rgb, {"bands": ["B4", "B3", "B2"], "min": 0, "max": 0.3}, "Composição")
    camada_ee(m, mascara.selfMask(), {"palette": ["red"]}, "Mudança")
    salvar_html(m, "relatorio.html", titulo="Mudança detectada")

O HTML abre em qualquer navegador, com controle de camadas (ligar/desligar).
O PNG serve para anexar em documento.

Atenção: as URLs de tiles do Earth Engine embutidas no HTML expiram depois de
algumas horas. Para um mapa permanente, exporte o raster (GeoTIFF) e publique-o.
"""
import urllib.request

import ee
import folium


def criar_mapa(centro: list, zoom: int = 12) -> folium.Map:
    """Mapa base com OpenStreetMap e imagem de satélite (Esri) como fundos."""
    m = folium.Map(location=centro, zoom_start=zoom, tiles=None, control_scale=True)
    folium.TileLayer("openstreetmap", name="Mapa (OSM)").add_to(m)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/"
              "World_Imagery/MapServer/tile/{z}/{y}/{x}",
        # Crédito que a Esri pede para o World Imagery (também em capturas de tela).
        attr="Tiles &copy; Esri &mdash; Source: Esri, Maxar, Earthstar Geographics, "
             "and the GIS User Community",
        name="Satélite (Esri)",
    ).add_to(m)
    return m


def camada_ee(mapa: folium.Map, imagem: ee.Image, vis: dict, nome: str,
              mostrar: bool = True) -> None:
    """Adiciona uma imagem do Earth Engine como camada de tiles no mapa."""
    mapid = imagem.getMapId(vis)
    folium.TileLayer(
        tiles=mapid["tile_fetcher"].url_format,
        attr="Google Earth Engine",
        name=nome,
        overlay=True,
        control=True,
        show=mostrar,
    ).add_to(mapa)


def pontos(mapa: folium.Map, lista: list, nome: str) -> None:
    """Adiciona marcadores. lista = [(lat, lon, rotulo, cor), ...], cor em nome
    CSS/hex (ex. 'green', '#d73027')."""
    grupo = folium.FeatureGroup(name=nome)
    for lat, lon, rotulo, cor in lista:
        folium.CircleMarker(
            location=[lat, lon], radius=7, popup=rotulo, tooltip=rotulo,
            color="white", weight=1, fill=True, fill_color=cor, fill_opacity=0.9,
        ).add_to(grupo)
    grupo.add_to(mapa)


def salvar_html(mapa: folium.Map, caminho: str, titulo: str | None = None) -> None:
    """Finaliza (controle de camadas + título) e grava o HTML."""
    folium.LayerControl(collapsed=False).add_to(mapa)
    if titulo:
        mapa.get_root().html.add_child(folium.Element(
            f'<div style="position:fixed;top:10px;left:50%;transform:translateX(-50%);'
            f'z-index:9999;background:white;padding:6px 16px;border-radius:6px;'
            f'box-shadow:0 1px 4px rgba(0,0,0,.4);font:600 15px sans-serif;">{titulo}</div>'
        ))
    mapa.save(caminho)


def salvar_png(imagem: ee.Image, vis: dict, regiao: ee.Geometry, caminho: str,
               dimensao: int = 1024) -> None:
    """Exporta uma imagem EE como PNG estático (para anexar em relatório/doc).
    dimensao = lado maior em pixels. Região grande + dimensão alta pode
    estourar o limite do getThumbURL: reduza dimensao se der erro."""
    params = dict(vis)
    params.update({"region": regiao, "dimensions": dimensao, "format": "png"})
    url = imagem.getThumbURL(params)
    urllib.request.urlretrieve(url, caminho)
