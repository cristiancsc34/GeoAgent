# Detecção de nuvem/sombra e máscara cloud-free

Fonte: Qiusheng Wu, *GeoAI with Python* (2026), p. 178-183

[ ] não validado — testar rodando

## O que faz
Identifica, pixel a pixel, se cada ponto da cena está com céu limpo, nuvem espessa, nuvem fina ou sombra de nuvem — e a partir disso gera uma máscara binária de "pixels utilizáveis" (cloud-free). É um passo de pré-processamento essencial antes de qualquer classificação, detecção de mudança ou monitoramento de vegetação, porque nuvem/sombra contamina o sinal espectral. O livro resolve isso com um modelo de deep learning pronto (OmniCloudMask), diferente da abordagem tradicional do GEE que usa bandas de qualidade (QA60) ou algoritmos baseados em regras espectrais (ex.: s2cloudless).

## Passos
1. Ter a imagem de entrada com pelo menos 3 bandas: Vermelho, Verde e NIR (o modelo é "sensor-agnostic" — funciona com Sentinel-2, Landsat 8, PlanetScope, Maxar, desde que essas 3 bandas estejam presentes).
2. Rodar o modelo pré-treinado OmniCloudMask sobre o raster, especificando o índice de cada banda (red_band, green_band, nir_band).
3. O modelo devolve uma máscara com 4 classes por pixel: 0 = céu limpo, 1 = nuvem espessa, 2 = nuvem fina, 3 = sombra de nuvem.
4. Calcular estatísticas da cena (% de céu limpo, % de nuvem, % de sombra) para decidir se a cena é utilizável.
5. Visualizar a máscara sobreposta a uma composição falsa-cor (NIR/Red/Green) para conferência visual.
6. Limpar a máscara (remover ruído/pixels isolados), converter para vetor (polígonos) e suavizar as bordas dos polígonos — útil para relatório/GIS, não estritamente necessário para mascarar pixels.
7. Gerar a máscara binária "cloud-free": por padrão só pixels "Clear" contam como utilizáveis; dá para incluir nuvem fina ou sombra como aceitáveis dependendo da tolerância da análise seguinte.

## Pontos de atenção
- Essa é uma abordagem de deep learning (modelo de segmentação treinado), diferente do cloud masking tradicional do GEE que usa a banda QA60 do Sentinel-2 ou o algoritmo s2cloudless/Cloud Score+ — mas o objetivo final (mapa de pixels utilizáveis) é o mesmo. Vale considerar isso como uma alternativa/complemento ao pipeline atual do GEE, não substituto direto sem adaptação (o modelo do livro roda em Python/PyTorch, fora do Code Editor).
- A escolha de quais classes contam como "usável" (só clear, ou clear + nuvem fina) é uma decisão de trade-off: mais permissivo aumenta a área utilizável mas arrisca deixar contaminação residual entrar na análise seguinte (ex.: composição sem nuvem teria pixels levemente nublados).
- O passo de limpeza de máscara (remover manchas pequenas isoladas) é importante porque modelos de segmentação tendem a gerar ruído de poucos pixels que não representam nuvem real — isso se aplica também a qualquer máscara cloud gerada por regras no GEE.
- Este workflow do livro é para uma única cena/data. Para compor um mosaico "sem nuvem" ao longo do tempo (equivalente ao que se faz com `ee.ImageCollection.median()` filtrando por nuvem no GEE), seria necessário aplicar essa máscara pixel a pixel a cada imagem da coleção e depois agregar — o livro não mostra esse passo de composição temporal explicitamente neste capítulo.
