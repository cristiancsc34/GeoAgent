# NDVI e band math com Rioxarray (fora do Earth Engine)
Fonte: Qiusheng Wu, *Introduction to GIS Programming* (2025), p. 242-245 (Cap. 19, seção 19.10)

[ ] não validado — testar rodando

## O que faz
Mostra como calcular índices espectrais (NDVI e, por extensão, qualquer índice de banda) em imagens raster já baixadas localmente, usando Rioxarray/NumPy em vez do servidor do Earth Engine. Útil como plano B quando os dados já estão em disco (GeoTIFF baixado do GEE via export, ou de outra fonte) e não se quer depender de processamento server-side.

## Passos
1. Carregar a imagem multibanda com `rioxarray.open_rasterio(caminho_ou_url)` — isso cria um DataArray Xarray com dimensões `(band, y, x)` e metadados geoespaciais (CRS, transform) já anexados.
2. Selecionar as bandas necessárias pelo índice da banda, ex.: banda 4 = vermelho, banda 5 = infravermelho próximo (varia conforme o sensor — conferir a ordem de bandas do produto usado).
3. Calcular o índice com álgebra de array direta: NDVI = (NIR - Red) / (NIR + Red).
4. Tratar casos degenerados: usar `.clip(min=-1, max=1)` para forçar o intervalo válido do NDVI e `.where(np.isfinite(...))` para descartar divisões por zero (pixels onde NIR + Red = 0, tipicamente água profunda ou nodata).
5. Anexar metadados descritivos ao resultado (`.attrs["long_name"]`, `.attrs["description"]`) — boa prática para rastreabilidade, mas opcional.
6. Visualizar com `.plot.imshow()` (matplotlib por baixo), aplicando uma paleta divergente (ex. `RdYlGn`) e limites (`vmin`/`vmax`) escolhidos para realçar o contraste vegetação/não-vegetação.
7. Para uma leitura tabular rápida, aplicar limiares e contar pixels: NDVI > 0.2 como vegetação, NDVI < 0 como água, entre 0 e 0.2 como solo exposto/urbano — e calcular percentuais sobre o total de pixels da cena.

## Pontos de atenção
- A fórmula do NDVI é simples, mas o resultado só é confiável se a imagem de entrada já estiver em reflectância de superfície calibrada (não em número digital bruto) — o livro não entra nesse detalhe de calibração aqui, então vale conferir a documentação do produto usado antes de aplicar a fórmula direto.
- Os limiares de classificação (0.2 para vegetação, 0 para água) são regras de bolso genéricas do livro, não valores validados cientificamente para um bioma específico — para uso real em detecção de desmatamento/construção seria necessário calibrar esses limiares com dados de campo ou verdade terrestre da área de interesse.
- Essa técnica é equivalente em espírito ao `.expression()` ou álgebra de banda direta (`.subtract().divide()`) já vista no Earth Engine (`ndvi = image.normalizedDifference(['B5','B4'])` no GEE JS, ou o cálculo manual mostrado no Cap. 23 do mesmo livro) — a diferença é só onde a conta roda: localmente com NumPy/Xarray vs. no servidor do GEE.
- Para quem trabalha direto no Earth Engine, essa nota é mais um "fallback" (processar um recorte já exportado do GEE) do que o fluxo principal.
