"""
Exemplo mínimo: área de um município no Google Earth Engine.

Antes de rodar:
    pip install -e .
    export EE_KEY_PATH=/caminho/para/conta-de-servico.json   # Windows: $env:EE_KEY_PATH="C:\\...\\chave.json"
    export EE_PROJECT=seu-projeto-no-google-cloud

Rodar:
    python examples/area_municipio.py
    python examples/area_municipio.py "Sao Jose" "Santa Catarina"

O script mede a área de duas formas e mostra as duas:
  1. área geodésica do polígono (ee.Geometry.area)
  2. soma de pixels de 30 m com ee.Image.pixelArea (o método usado para
     medir áreas de máscaras, como desmatamento ou água)
Se as duas diferem em mais de ~1%, a escala de 30 m está grossa para a área.

Limite: o polígono vem do FAO GAUL (limite internacional aproximado). Para
documento formal no Brasil, use o limite oficial do IBGE.
"""
import sys

import ee

from geo_claude_toolkit.gee_helpers import aoi_municipio, conectar, somar_area_ha


def main() -> None:
    municipio = sys.argv[1] if len(sys.argv) > 1 else "Florianopolis"
    estado = sys.argv[2] if len(sys.argv) > 2 else "Santa Catarina"

    conectar()  # lê EE_KEY_PATH e EE_PROJECT
    aoi = aoi_municipio(municipio, estado=estado)

    # QUEBRA: nome sem acento e igual ao GAUL; se vier 0 ha, confira a grafia.
    ha_poligono = aoi.area(maxError=1).divide(10000).getInfo()
    mascara = ee.Image.constant(1).clip(aoi)
    ha_pixels = somar_area_ha(mascara, aoi, escala=30).getInfo()

    print(f"{municipio} ({estado}) — fonte do limite: FAO GAUL 2015 nível 2")
    print(f"  área do polígono:          {ha_poligono:,.0f} ha")
    print(f"  soma de pixels (30 m):     {ha_pixels:,.0f} ha")
    if ha_poligono:
        print(f"  diferença entre métodos:   {100 * (ha_pixels - ha_poligono) / ha_poligono:+.2f}%")


if __name__ == "__main__":
    main()
