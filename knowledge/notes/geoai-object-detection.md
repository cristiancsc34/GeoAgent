# Detecção de objetos (object detection): localizar edificações/veículos individuais

Fonte: Qiusheng Wu, *GeoAI with Python* (2026), p. 129-145

[ ] não validado — testar rodando

## O que faz
Localiza e classifica objetos individuais numa imagem usando caixas delimitadoras (bounding boxes), diferente de segmentação (que classifica pixel a pixel sem separar objetos individuais) e de classificação de cena (que rotula a imagem inteira). Útil para contar/localizar itens discretos: edificações novas isoladas, veículos, piscinas, placas solares — cenário relevante para inventariar construções irregulares como pontos/objetos individuais em vez de uma máscara contínua.

## Passos
1. Entender os conceitos-base antes de treinar: bounding box (retângulo definido por 4 coordenadas), confidence score (confiança da predição, 0 a 1), IoU — Intersection over Union (sobreposição entre caixa prevista e caixa real, usada tanto no treino quanto na avaliação), Non-Maximum Suppression — NMS (remove caixas duplicadas sobre o mesmo objeto, mantendo só a de maior confiança).
2. Escolher a arquitetura conforme a prioridade do projeto:
   - Faster R-CNN (two-stage): melhor equilíbrio precisão/velocidade, é o padrão recomendado quando acurácia importa mais que velocidade.
   - YOLO / RetinaNet / FCOS (single-stage): mais rápidos, melhores para processar grandes volumes de imagem ou monitoramento quase em tempo real.
   - DETR e variantes (transformer): raciocinam sobre contexto global da imagem, evitam ajuste manual de anchor boxes.
   - OWL-ViT / Grounding DINO (zero-shot): detectam objetos descritos por texto livre (ex.: "guindaste de construção") sem precisar de dataset rotulado específico — útil para prototipagem rápida antes de investir em dataset próprio.
3. Preparar o dataset em formato COCO (um arquivo JSON com todas as anotações) ou YOLO (um arquivo .txt por imagem, coordenadas normalizadas 0-1).
4. Treinar o modelo especificando a arquitetura via parâmetro `model_name` (ex.: `fasterrcnn_resnet50_fpn_v2`).
5. Avaliar com mAP (mean Average Precision): métrica-padrão que resume precisão e recall do detector; comparar mAP@0.5 (exige só 50% de sobreposição — mais tolerante) contra mAP@0.5:0.95 (métrica COCO completa, mais rigorosa quanto à localização exata).
6. Rodar inferência em lote sobre múltiplas imagens e georreferenciar as caixas detectadas, convertendo para feições vetoriais integráveis em GIS.

## Pontos de atenção
- A escolha do detector depende muito da relação entre resolução da imagem e tamanho do objeto-alvo: objetos pequenos (poucos pixels, ex. veículo em imagem de 1m) exigem arquiteturas com Feature Pyramid Network forte; objetos grandes relativos à resolução (ex. edificação em imagem de 30cm) são mais fáceis e quase qualquer arquitetura funciona bem — combinar essa escolha com a resolução real disponível no projeto (Sentinel-2 a 10m provavelmente não resolve objetos pequenos; precisaria de imagem de resolução mais alta para detecção de objeto).
- mAP@0.5 costuma bastar quando o objetivo é contar/confirmar presença (ex. "existe construção nova aqui?"); thresholds mais rígidos (mAP@0.75 ou mAP@0.5:0.95) importam quando a localização exata da borda precisa ser precisa para uso em GIS.
- Detectores zero-shot (Grounding DINO, OWL-ViT) têm acurácia menor que um detector treinado especificamente, mas são um bom primeiro passo exploratório antes de investir tempo anotando um dataset de construção irregular do zero.
- Este capítulo produz caixas retangulares, não os limites exatos do objeto — se o objetivo final é medir área construída com precisão, segmentação (ou instance segmentation, que combina os dois) é mais adequada que object detection puro.
