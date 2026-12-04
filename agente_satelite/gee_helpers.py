"""
Helpers para usar o Google Earth Engine sem navegador (headless), via conta de
serviço do Google Cloud.

Configuração (o primeiro que existir vale):

    Chave   1. argumento `chave` de conectar()
            2. variável de ambiente EE_KEY_PATH
            3. caminho padrão .secrets/ee-key.json (na pasta atual ou na raiz
               do repositório). A pasta .secrets/ é ignorada pelo git.
    Projeto 1. argumento `projeto` de conectar()
            2. variável de ambiente EE_PROJECT
            3. campo "project_id" de dentro do próprio JSON da chave

Ou seja: basta salvar a chave em .secrets/ee-key.json e chamar conectar().

Uso:

    from agente_satelite.gee_helpers import conectar, aoi_municipio, somar_area_ha

    conectar()
    aoi = aoi_municipio("Florianopolis", estado="Santa Catarina")

Instalação do pacote: na raiz do repositório, `pip install -e .`
"""
import json
import os
from pathlib import Path

import ee

_inicializado = False

# Onde procurar a chave quando EE_KEY_PATH não está definida, nesta ordem.
CAMINHOS_PADRAO_CHAVE = [
    Path(".secrets") / "ee-key.json",                                   # pasta atual
    Path(__file__).resolve().parents[1] / ".secrets" / "ee-key.json",  # raiz do repositório
]


class ConfiguracaoAusente(RuntimeError):
    """Chave do Earth Engine não encontrada, ou projeto não identificado."""


def _projeto_da_chave(chave: str) -> str | None:
    """Lê o campo project_id do JSON da conta de serviço (None se não der)."""
    try:
        with open(chave, encoding="utf-8") as arquivo:
            return json.load(arquivo).get("project_id")
    except (OSError, ValueError, AttributeError):
        return None


def _ler_configuracao(projeto: str | None, chave: str | None) -> tuple[str, str]:
    chave = chave or os.environ.get("EE_KEY_PATH")
    if not chave:
        chave = next((str(c) for c in CAMINHOS_PADRAO_CHAVE if c.is_file()), None)
    if not chave:
        raise ConfiguracaoAusente(
            "Chave do Earth Engine não encontrada. Salve o JSON da conta de serviço em "
            ".secrets/ee-key.json (pasta ignorada pelo git) ou defina EE_KEY_PATH com o "
            "caminho do arquivo. Veja o README, seção 'Configuração'."
        )
    if not os.path.isfile(chave):
        # QUEBRA: caminho com aspas sobrando ou barra invertida mal escapada no Windows.
        raise ConfiguracaoAusente(f"EE_KEY_PATH aponta para um arquivo que não existe: {chave}")
    projeto = projeto or os.environ.get("EE_PROJECT") or _projeto_da_chave(chave)
    if not projeto:
        # QUEBRA: o projeto da conta de serviço pode não ser o registrado no Earth Engine;
        # nesse caso defina EE_PROJECT explicitamente.
        raise ConfiguracaoAusente(
            "Projeto do Google Cloud não identificado. Defina EE_PROJECT com o ID do projeto."
        )
    return projeto, chave


def conectar(projeto: str | None = None, chave: str | None = None) -> None:
    """Autentica no Earth Engine via conta de serviço. Idempotente: pode
    chamar mais de uma vez sem custo.

    projeto/chave: opcionais. Sem eles, usa EE_PROJECT/EE_KEY_PATH do ambiente e,
    na falta, .secrets/ee-key.json e o project_id de dentro dela.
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
    use o limite oficial do IBGE: os bairros já estão no módulo `limites`; a
    malha municipal do IBGE ainda não tem função própria (issue #3).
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
