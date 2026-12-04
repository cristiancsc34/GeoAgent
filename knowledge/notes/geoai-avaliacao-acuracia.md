# Avaliação de acurácia: matriz de confusão, mAP e IoU

Fonte: Qiusheng Wu, *GeoAI with Python* (2026), p. 119-121, 134-135, 148, 190, 247

[ ] não validado — testar rodando

## O que faz
Reúne as métricas que o livro usa, espalhadas em cada capítulo de tarefa, para medir se um modelo está funcionando bem: matriz de confusão e precisão/recall/F1 para classificação de cena, mAP e IoU para detecção de objeto, IoU e F1 por classe para segmentação, RMSE/R² para regressão de pixel (ex. previsão de NDVI). Não existe um capítulo único de "avaliação" no livro — cada tarefa tem sua métrica própria, apresentada dentro do respectivo capítulo.

## Passos

### Classificação de cena (cap. 7) — precision, recall, F1, matriz de confusão
1. Rodar o modelo treinado sobre o conjunto de teste (nunca visto durante treino/validação).
2. Para cada classe, calcular: precision = acertos previstos como X / total previsto como X; recall = acertos da classe X / total real da classe X; F1 = média harmônica de precision e recall.
3. Montar a matriz de confusão: linhas = classe real, colunas = classe prevista; diagonal = acertos, fora da diagonal = erros.
4. Normalizar a matriz por linha (dividir cada linha pelo total da classe real) quando as classes têm tamanhos muito diferentes — revela taxa de erro relativa, não só volume absoluto.
5. Procurar "pontos quentes" fora da diagonal: indicam pares de classes que o modelo confunde sistematicamente (geralmente classes visualmente parecidas).

### Detecção de objeto (cap. 8) — mAP, IoU, curvas precisão-recall
1. Definir se uma detecção é "acerto" (true positive) com base num limiar de IoU (sobreposição entre caixa prevista e caixa real) — os thresholds comuns são 0.5 (tolerante) e 0.5:0.95 (rigoroso, é o padrão COCO).
2. Calcular precisão e recall variando o limiar de confiança da detecção, plotando a curva precisão-recall.
3. A área sob essa curva por classe é a Average Precision (AP); a média das AP de todas as classes é o mAP.

### Segmentação (cap. 9) — IoU e F1 por classe
1. Acompanhar curvas de loss e IoU de treino/validação por época — se a validação piora enquanto o treino melhora, é sinal de overfitting.
2. Reportar IoU por classe, não só a média geral — em datasets desbalanceados (comum em land cover), a métrica agregada pode esconder desempenho ruim nas classes raras.

### Regressão de pixel (cap. 13, ex. previsão de NDVI) — RMSE e R²
1. RMSE (erro quadrático médio) fica na mesma unidade da variável prevista — o livro cita um RMSE de 0.05 para NDVI como exemplo de erro interpretável diretamente.
2. R² mede o quanto da variância dos dados reais é explicada pela previsão do modelo.

## Pontos de atenção
- O livro não menciona o coeficiente Kappa. Não é uma lacuna a lamentar: a literatura atual de sensoriamento remoto desaconselha o Kappa (Pontius & Millones 2011, *International Journal of Remote Sensing* 32(15), "Death to Kappa"; Olofsson et al. 2014, *Remote Sensing of Environment* 148, "Good practices for estimating area and assessing accuracy of land change"). O recomendado é reportar a matriz de confusão com acurácia do usuário e do produtor por classe e, quando o produto é área, a área estimada com intervalo de confiança. Se um edital ou norma exigir Kappa, informe, mas não decida nada por ele. (Corrigido em 2026-12-04: a versão anterior desta nota recomendava complementar com Kappa.)
- Autocorrelação espacial é citada como o principal risco de "vazamento" de dados entre treino e teste (cap. 1.3.2 e cap. 6.8): dividir aleatoriamente pixels/chips de uma mesma cena tende a gerar métricas de acurácia artificialmente otimistas, porque chips vizinhos compartilham características. A recomendação do livro é sempre separar treino/validação/teste por região ou cena inteira, com buffer espacial entre as áreas, nunca por amostragem aleatoria dentro da mesma cena.
- Ao decidir o limiar de IoU ou de confiança/probabilidade (comum tanto em object detection quanto em change detection com ChangeStar), há sempre um trade-off explícito entre sensibilidade (detectar mais, com mais falsos positivos) e especificidade (detectar menos, com mais confiança) — a escolha do limiar deve refletir o custo de cada tipo de erro no caso de uso real (ex.: para fiscalização de construção irregular, um falso negativo pode ser mais caro que um falso positivo, o que sugeriria limiar mais baixo/sensível).
