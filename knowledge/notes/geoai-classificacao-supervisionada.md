# Classificação de imagem: do Random Forest ao deep learning

Fonte: Qiusheng Wu, *GeoAI with Python* (2026), p. 16-17, 111-126, 316-320

[ ] não validado — testar rodando

## O que faz
Classifica uma imagem inteira (ou um chip/tile) em uma categoria única — por exemplo "floresta", "área residencial", "cultivo agrícola". O livro trata isso como "image recognition" e mostra dois caminhos: o clássico (Random Forest/SVM sobre atributos calculados manualmente, como NDVI e textura) e o moderno (rede neural convolucional que aprende os atributos sozinha a partir dos pixels). Para quem trabalha no GEE, o caminho clássico é o que mais se parece com o que dá para fazer direto no GEE JavaScript; o caminho deep learning é o que o livro realmente ensina em detalhe (em Python/PyTorch), não em GEE.

## Passos

### Caminho clássico (RF/SVM) — o que o livro descreve como pano de fundo, não como tutorial GEE
1. Calcular manualmente as features de entrada: estatísticas de reflectância por banda, índices espectrais (NDVI, NDWI), medidas de textura (GLCM).
2. Alimentar essas features em um classificador Random Forest ou SVM.
3. Esse é o approach tradicional citado como "state of the art" dos anos 1990-2000, hoje ainda muito usado quando dados rotulados são escassos ou processamento é limitado — o livro confirma que RF continua amplamente usado para land cover mapping, especialmente sobre embeddings pré-computados (ver cap. 16.10).

### Caminho deep learning (o que o livro efetivamente ensina, em Python)
1. Organizar o dataset no formato "ImageFolder": uma pasta por classe, contendo os chips de imagem daquela classe.
2. Escolher uma arquitetura pré-treinada em ImageNet: ResNet-50 é a recomendação padrão (bom equilíbrio custo/precisão); EfficientNet-B0 é mais leve e rápida; Vision Transformers e ConvNeXt para datasets grandes.
3. Fazer fine-tuning (transfer learning) em vez de treinar do zero — aproveita os filtros de baixo nível (bordas, texturas) já aprendidos em imagens naturais, precisando de bem menos dados rotulados.
4. Dividir o dataset em treino/validação/teste (o exemplo do livro usa split 70/15/15).
5. Treinar por poucas épocas (5 épocas já convergem bem num modelo pré-treinado, no exemplo com o dataset EuroSAT).
6. Avaliar no conjunto de teste (nunca visto durante o treino) e gerar matriz de confusão.

## Pontos de atenção
- O livro usa o dataset EuroSAT (imagens Sentinel-2 RGB, 64x64 pixels, 10 classes de uso do solo) como exemplo didático — não é dado brasileiro nem tem classes de "construção irregular", mas serve como referência de pipeline.
- Classes visualmente parecidas (ex.: "cultivo anual" vs "cultivo permanente") são as que mais geram confusão — vale antecipar isso ao definir as classes de um projeto próprio (ex.: "construção regular" vs "irregular" pode ter ambiguidade visual alta).
- Split aleatório ingênuo de pixels/chips de uma mesma cena tende a superestimar a acurácia por causa de autocorrelação espacial — o livro recomenda separar treino/validação/teste por região ou cena inteira, não por chip individual embaralhado (ver nota de avaliação de acurácia).
- Este capítulo classifica a cena inteira, não pixel a pixel — para mapear área de desmatamento ou construção dentro de uma cena, o que se aplica é segmentação semântica (ver nota separada), não este classificador de cena.
