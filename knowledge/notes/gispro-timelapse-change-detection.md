# Timelapse Earth Engine — detecção visual de mudança (urbanização/desmatamento)
Fonte: Qiusheng Wu, *Introduction to GIS Programming* (2025), p. 394-399 (Cap. 23, seção 23.13)

[ ] não validado — testar rodando

## O que faz
Explica como o geemap gera animações GIF a partir de séries temporais de imagens de satélite (Landsat, Sentinel-2, MODIS), compactando anos/décadas de observações em poucos segundos de vídeo. É a ferramenta certa para *mostrar* mudança ao longo do tempo (expansão urbana, desmatamento, retração de geleiras) antes mesmo de rodar qualquer análise quantitativa — bom para validação visual rápida de uma área suspeita.

## Passos
1. Definir a região de interesse como um `ee.Geometry.BBox` (retângulo) ou geometria desenhada no mapa.
2. Escolher a fonte de dados conforme a necessidade:
   - Landsat: cobre 1972-presente, melhor para mudanças de longo prazo (décadas). A função de timelapse do geemap já lida internamente com mascaramento de nuvem, correção atmosférica e composição temporal (você não escreve esse pipeline na mão).
   - Sentinel-2: resolução espacial melhor (10-20m) mas só a partir de 2015; revisita a cada ~5 dias — melhor para mudanças rápidas/sazonais que precisam de mais detalhe espacial.
   - MODIS: resolução grosseira (250m-1km) mas cobertura diária e global — bom para fenômenos de larga escala (ex. ciclo sazonal de vegetação via NDVI), não para lotes individuais.
3. Chamar a função de timelapse correspondente (`landsat_timelapse`, `sentinel2_timelapse`, `modis_ndvi_timelapse`) passando: região, ano/data inicial e final, combinação de bandas, nome do arquivo GIF de saída, frames por segundo, título.
4. Escolher a combinação de bandas conforme o que se quer realçar:
   - Cor natural (Red, Green, Blue): visualização intuitiva.
   - Falsa cor (NIR, Red, Green): destaca vegetação em vermelho — bom para desmatamento (queda abrupta de vermelho = perda de vegetação).
   - SWIR1, NIR, Red: contrasta bem água, vegetação e área construída — combinação citada no livro especificamente para mostrar expansão urbana e reclamação de terra.
5. Exibir o GIF gerado com a função de visualização do geemap.

## Pontos de atenção
- O mascaramento de nuvem no `landsat_timelapse` é automático/interno — o livro não detalha o algoritmo usado, então para controle fino (ex. threshold de QA band customizado) provavelmente é preciso montar o pipeline manualmente em vez de usar a função de conveniência.
- Timelapse é uma ferramenta de inspeção visual, não substitui detecção de mudança quantitativa (diferença de NDVI entre duas datas, classificação multitemporal) — serve para triagem rápida de áreas a investigar.
- A escolha de banda SWIR1/NIR/Red para expansão urbana é uma dica direta e reaproveitável para o caso de uso "construção irregular": áreas recém-construídas tendem a aparecer com resposta espectral distinta de solo exposto/vegetação nessa combinação.
- Equivalente no Code Editor JS: a lógica de composição temporal + geração de GIF usa `ui.Thumbnail`/`ee.Image.getVideoThumbURL` ou os moldes de "Timelapse" nativos do GEE — não é a mesma função `geemap.landsat_timelapse`, que é exclusiva do pacote Python.
