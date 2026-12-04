# Detecção de mudança (change detection): métodos clássicos e deep learning

Fonte: Qiusheng Wu, *GeoAI with Python* (2026), p. 223-236

[ ] não validado — testar rodando

## O que faz
Compara duas imagens da mesma área em datas diferentes e aponta onde houve mudança real na superfície (construção nova, desmatamento, expansão urbana, dano por desastre). É o capítulo mais diretamente aplicável a quem quer detectar construção irregular e desmatamento, porque cobre tanto métodos simples que dá para implementar direto no GEE JavaScript quanto um modelo de deep learning pronto (mas em Python).

## Passos

### Método 1 — Differencing (subtração de bandas), portável para GEE JS
1. Pegar a mesma banda (ex.: NIR) das duas datas, já co-registradas e (idealmente) corrigidas atmosfericamente.
2. Subtrair pixel a pixel: `diff = imagem_data2 - imagem_data1`.
3. Definir um limiar (threshold) para separar "mudou" de "não mudou" — o livro usa 2 desvios-padrão da diferença como ponto de partida, mas cita alternativas como limiar automático de Otsu ou ajuste empírico observando áreas de mudança conhecida.
4. Pixels com `abs(diff) > limiar` viram a máscara binária de mudança.

### Método 2 — Change Vector Analysis (CVA), mais robusto que differencing simples
1. Usar duas ou mais bandas (ex.: Red e NIR) e tratar cada pixel como um vetor no espaço espectral.
2. Calcular a magnitude da mudança: `magnitude = sqrt(delta_red² + delta_nir²)`.
3. Calcular também a direção do vetor de mudança (`arctan2(delta_nir, delta_red)`) — a direção ajuda a inferir o tipo de mudança (ex.: vegetação virando solo exposto tem uma assinatura direcional característica de queda de NIR e alta de vermelho).
4. Aplicar limiar sobre a magnitude (o exemplo do livro usa percentil 95) para isolar mudanças significativas.
5. Como vantagem sobre differencing simples: ao usar a direção do vetor, dá para começar a classificar o tipo de mudança sem precisar de dados rotulados.

### Método 3 — Deep learning com redes siamesas / ChangeStar (Python, não replicável direto em GEE JS)
1. Arquitetura siamesa: duas imagens passam por dois ramos idênticos (pesos compartilhados) de uma rede, extraindo features comparáveis no mesmo espaço.
2. Um módulo de comparação (diferença, concatenação ou atenção) identifica onde os mapas de features divergem entre as duas datas.
3. O modelo ChangeStar (usado no livro) é treinado para detectar mudança e segmentar edificações simultaneamente em cada data — ou seja, ele entrega três saídas: máscara de mudança, segmentação de edificações na data 1, segmentação de edificações na data 2.
4. Usa pesos pré-treinados (Changen2) que generalizam para novas regiões sem re-treino.
5. Permite ajustar o threshold de probabilidade de mudança (padrão 0.5): baixar aumenta sensibilidade (mais falsos positivos), subir aumenta especificidade (perde mudanças reais).
6. Exporta resultado como GeoTIFF georreferenciado e como polígonos vetoriais (GeoPackage) prontos para GIS.

## Pontos de atenção
- Antes de qualquer comparação entre datas, é essencial que as duas imagens estejam bem co-registradas (alinhadas pixel a pixel) — mesmo um desalinhamento de sub-pixel gera "mudanças" falsas ao longo de bordas de alto contraste.
- Diferenças de ângulo solar, atmosfera, sombra de nuvem e fenologia (estação do ano) entre as duas datas produzem variação espectral que não é mudança real — comparar imagens da mesma época do ano ajuda a mitigar isso.
- Mudanças sazonais (árvore perdendo folha, cultivo em ciclo) não devem ser confundidas com mudança permanente (construção, desmatamento) — a escolha do intervalo entre as duas datas (dias vs meses vs anos) depende do tipo de mudança que se quer captar.
- Em resolução mais grosseira (ex.: Landsat 30m), um pixel "misto" (parte construção, parte quintal) pode diluir o sinal de uma construção nova pequena — resolução mais fina resolve isso mas aumenta volume de dados e sensibilidade a desalinhamento.
- O modelo ChangeStar do livro foi treinado/testado especificamente para mudança de edificações (exemplo: expansão suburbana em Las Vegas, NAIP 2019 vs 2022) — não é validado no livro para desmatamento; teria que ser adaptado ou usado só como referência conceitual de arquitetura.
- Os métodos clássicos (differencing, CVA) são os que fazem mais sentido para portar diretamente para o Code Editor GEE em JavaScript, já que não dependem de PyTorch.
