"""
Helpers para usar o Google Earth Engine sem navegador (headless), via conta de
serviço do Google Cloud.

Configuração, por variáveis de ambiente:

    EE_KEY_PATH  caminho do arquivo JSON da conta de serviço
                 (guarde FORA do repositório e nunca faça commit dele)
    EE_PROJECT   ID do projeto do Google Cloud com a API do Earth Engine ativada

Uso:

    from geo_claude_toolkit.gee_helpers import conectar, aoi_municipio, somar_area_ha

    conectar()
    aoi = aoi_municipio("Florianopolis", estado="Santa Catarina")

Instalação do pacote: na raiz do repositório, `pip install -e .`
"""
import os

import ee

_inicializado = False


class ConfiguracaoAusente(RuntimeError):
    """EE_KEY_PATH ou EE_PROJECT não foram definidas, ou a chave não existe."""


def _ler_configuracao(projeto: str | None, chave: str | None) -> tuple[str, str]:
    projeto = projeto or os.environ.get("EE_PROJECT")
    chave = chave or os.environ.get("EE_KEY_PATH")
    faltando = [nome for nome, valor in (("EE_KEY_PATH", chave), ("EE_PROJECT", projeto))
                if not valor]
    if faltando:
        raise ConfiguracaoAusente(
            "Falta configurar: " + ", ".join(faltando) + ". "
            "Defina EE_KEY_PATH (caminho do JSON da conta de serviço) e EE_PROJECT "
            "(ID do projeto no Google Cloud). Veja o README, seção 'Configuration'."
        )
    if not os.path.isfile(chave):
        # QUEBRA: caminho com aspas sobrando ou barra invertida mal escapada no Windows.
        raise ConfiguracaoAusente(f"EE_KEY_PATH aponta para um arquivo que não existe: {chave}")
    return projeto, chave


def conectar(projeto: str | None = None, chave: str | None = None) -> None:
    """Autentica no Earth Engine via conta de serviço. Idempotente: pode
    chamar mais de uma vez sem custo.

    projeto/chave: opcionais. Sem eles, usa EE_PROJECT e EE_KEY_PATH do ambiente.
    """
    global _inicializado
    if _inicializado:
        return
    projeto, chave = _ler_configuracao(projeto, chave)
    credenciais = ee.ServiceAccountCredentials(None, chave)
    ee.Initialize(credenciais, project=projeto)
    _inicializado = True


def aoi_municipio(nome_gaul: str, estado: str | None = None,
                  bbox_fallback: list | None = None) -> ee.Geometry:
    """Geometria de um município via FAO GAUL nível 2, com fallback opcional.

    nome_gaul: nome como consta no dataset (sem acento, ex. "Florianopolis").
    estado: ADM1_NAME (ex. "Santa Catarina"). IMPORTANTE para nomes repetidos
        em mais de um estado (ex. "Sao Jose" existe em vários); sem esse filtro
        a geometria vira a união de todos os homônimos, silenciosamente errada.
    bbox_fallback: [oeste, sul, leste, norte] usado se o nome não bater.

    GAUL é um limite internacional aproximado. Para documento formal no Brasil,
    use o limite oficial do IBGE (módulo `limites`).
    """
    # QUEBRA: datasets do Earth Engine são descontinuados; se aparecer aviso de
    # deprecation para FAO/GAUL/2015, troque pelo ID da versão mais nova do catálogo.
    gaul2 = ee.FeatureCollection("FAO/GAUL/2015/level2")
    match = gaul2.filter(ee.Filter.eq("ADM2_NAME", nome_gaul))
    if estado:
        match = match.filter(ee.Filter.eq("ADM1_NAME", estado))
    if bbox_fallback:
        return ee.Geometry(ee.Algorithms.If(
            match.size().gt(0), match.geometry(), ee.Geometry.Rectangle(bbox_fallback)
        ))
    return match.geometry()


def somar_area_ha(mascara: ee.Image, geometria: ee.Geometry, escala: int = 30) -> ee.Number:
    """Soma a área (em hectares) dos pixels onde a máscara é válida/verdadeira.
    Usa ee.Image.pixelArea(), mais preciso que assumir pixel quadrado fixo."""
    m2 = ee.Image.pixelArea().updateMask(mascara).reduceRegion(
        reducer=ee.Reducer.sum(),
        geometry=geometria,
        scale=escala,
        maxPixels=1e9,
        tileScale=4,
    ).get("area")
    return ee.Number(m2).divide(10000)
