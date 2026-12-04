"""
Exemplo SEM chave nenhuma (não usa Earth Engine): área oficial de todos os
bairros de um município, direto da malha do Censo 2022 do IBGE, mais um mapa
HTML interativo.

Antes de rodar:
    pip install -e .

Rodar:
    python examples/bairros_ibge.py                      # Florianópolis/SC
    python examples/bairros_ibge.py SC "São José"        # outro município (UF, nome)

Saída: tabela no terminal e o arquivo bairros_<municipio>.html (abra no navegador).
Na primeira vez, baixa o arquivo de bairros do estado (guardado em ./data ou em
GEO_DATA_DIR) e reaproveita nas próximas.
"""
import sys
import unicodedata

import folium

from agente_satelite.limites import bairros_do_municipio
from agente_satelite.relatorio_mapa import criar_mapa, salvar_html


def br(numero: float) -> str:
    """1234.5 -> '1.234,5' (formato brasileiro)."""
    return f"{numero:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main() -> None:
    uf = (sys.argv[1] if len(sys.argv) > 1 else "SC").upper()
    municipio = sys.argv[2] if len(sys.argv) > 2 else "Florianópolis"

    try:
        tabela = bairros_do_municipio(uf, municipio)
    except ValueError as erro:
        # QUEBRA: nem todo município tem bairros oficiais na malha do IBGE.
        sys.exit(f"Erro: {erro}")

    print(f"\n{len(tabela)} bairros oficiais em {municipio}/{uf} (IBGE, Censo 2022)\n")
    print(f"{'Bairro':<32} {'Distrito':<26} {'Área (ha)':>10}")
    for _, linha in tabela.head(15).iterrows():
        print(f"{linha.NM_BAIRRO[:31]:<32} {str(linha.NM_DIST)[:25]:<26} {br(linha.area_ha):>10}")
    if len(tabela) > 15:
        print(f"... e mais {len(tabela) - 15}")
    print(f"\nSoma de todos os bairros: {br(tabela.area_ha.sum())} ha")
    print("Atenção: o IBGE só desenha bairro onde a prefeitura definiu bairro oficial. "
          "A soma pode ser bem menor que a área do município.")

    geo = tabela.to_crs("EPSG:4326")
    centro = geo.geometry.union_all().centroid
    mapa = criar_mapa(centro=[centro.y, centro.x], zoom=11)
    geo = geo.assign(area_txt=geo.area_ha.map(lambda a: f"{br(a)} ha"))
    folium.GeoJson(
        geo[["NM_BAIRRO", "NM_DIST", "area_txt", "geometry"]],
        name="Bairros oficiais (IBGE 2022)",
        style_function=lambda _: {"color": "#d95f02", "weight": 1.5, "fillOpacity": 0.15},
        highlight_function=lambda _: {"weight": 3, "fillOpacity": 0.35},
        tooltip=folium.GeoJsonTooltip(fields=["NM_BAIRRO", "NM_DIST", "area_txt"],
                                      aliases=["Bairro", "Distrito", "Área"]),
    ).add_to(mapa)
    sem_acento = unicodedata.normalize("NFKD", municipio.lower()).encode("ascii", "ignore").decode()
    saida = f"bairros_{sem_acento.replace(' ', '_')}.html"
    salvar_html(mapa, saida, titulo=f"Bairros oficiais de {municipio}/{uf} (IBGE, Censo 2022)")
    print(f"\nMapa salvo em {saida}. Abra no navegador e passe o mouse sobre os bairros.")


if __name__ == "__main__":
    main()
