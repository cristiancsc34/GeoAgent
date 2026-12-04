"""geo-claude-toolkit: helpers em Python para Google Earth Engine, base de
conhecimento em português e skills do Claude Code para sensoriamento remoto.

Módulos: gee_helpers (conexão e área no Earth Engine), limites (limites
administrativos IBGE/OSM e polígonos enviados) e relatorio_mapa (mapas HTML/PNG).
Importe o módulo que precisar, por exemplo:

    from geo_claude_toolkit.gee_helpers import conectar
"""

__version__ = "0.1.0"
__all__ = ["gee_helpers", "limites", "relatorio_mapa"]
