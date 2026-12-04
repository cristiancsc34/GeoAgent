# Segmentação semântica: building detection e land cover pixel a pixel

Fonte: Qiusheng Wu, *GeoAI with Python* (2026), p. 147-190

[ ] não validado — testar rodando

## O que faz
Classifica cada pixel individual de uma imagem em uma categoria (edificação, água, vegetação, nuvem, tipo de uso do solo), gerando um mapa temático na mesma resolução da imagem de entrada. É a técnica mais próxima do objetivo final de "detectar construção irregular e desmatamento" pixel a pixel, porque delimita a forma exata da área de interesse (diferente da classificação de cena inteira e do bounding box de detecção de objeto).

## Passos (padrão comum às 4 aplicações do capítulo: edificação, água, nuvem, land cover)
1. Preparar os dados: imagem raster (chips/tiles) + rótulo correspondente (máscara raster ou vetor rasterizado) com a mesma extensão espacial.
2. Escolher arquitetura e encoder: U-Net com encoder ResNet pré-treinado em ImageNet é a recomendação padrão do livro por ser confiável e treinar de forma eficiente. Alternativas: DeepLabV3+, FPN, PSPNet (todas disponíveis via a biblioteca `segmentation_models.pytorch`).
3. Entender a lógica encoder-decoder: o encoder comprime a imagem em features; o decoder reconstrói a resolução original produzindo o mapa de classes; conexões de salto ("skip connections") entre encoder e decoder preservam detalhes de borda que se perderiam na compressão.
4. Treinar o modelo especificando número de canais de entrada (ex.: 3 para RGB, 4 para NAIP com NIR) e número de classes de saída (2 para binário, 13 no exemplo de land cover do livro).
5. Avaliar com curvas de loss/IoU de treino e validação, e observar se classes minoritárias (ex.: solo exposto, alagados) estão sendo bem capturadas — métricas agregadas podem esconder desempenho ruim em classes raras.
6. Rodar inferência com "sliding window" (janela deslizante) sobre imagens maiores que a memória da GPU suporta de uma vez, depois costurar (stitch) os resultados.
7. Pós-processar: limpar máscara de ruído, converter raster para vetor (polígonos), suavizar bordas dos polígonos.

## Pontos de atenção
- Segmentação binária (ex.: edificação vs. fundo) e segmentação multi-classe (ex.: 13 classes de land cover) usam exatamente o mesmo pipeline — só muda o parâmetro `num_classes` e a função de perda/métricas passam a operar sobre todas as classes simultaneamente.
- Datasets de land cover costumam ser desbalanceados (ex.: classe "dossel de árvore" ocupa muito mais pixels que "área alagada rara") — remédios citados: perda ponderada por classe (class-weighted loss), focal loss, ou oversampling de tiles que contêm as classes raras. Isso é diretamente relevante para "construção irregular", que tende a ser minoritária numa cena.
- O exemplo de land cover do livro usa o esquema de 13 classes do projeto Chesapeake Bay (dado dos EUA) sobre imagens NAIP — não é diretamente aplicável ao Brasil, mas o pipeline (tiling, rasterização de rótulos, treino U-Net, inferência com sliding window) é genérico e replicável com dados próprios.
- Qualidade do rótulo é o fator que mais determina a qualidade final do modelo (mencionado repetidamente no livro): anotações incompletas, desalinhamento espacial entre imagem e rótulo (por erro de CRS ou digitalização), e efeitos de borda em tiles cortados no meio de um objeto são os erros mais comuns.
- Separar treino/validação/teste por região geográfica (não por chip aleatório) evita superestimar a acurácia — chips vizinhos da mesma cena compartilham características e "vazam" informação entre os conjuntos.
