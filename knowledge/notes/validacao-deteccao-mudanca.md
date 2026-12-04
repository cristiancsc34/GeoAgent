# Como validar detecção de mudança — fontes de erro e formas de conferir
Fonte: Qiusheng Wu, *GeoAI with Python* (2026) Cap. 12.3 (p.223-224, "Understanding Change Detection" e
"Challenges") + Cap. 7/9 (avaliação, p.119-121, 190). Complementado com
conhecimento de domínio (marcado como [domínio]).

Material de estudo — reescrito com palavras próprias, não transcrito.

[ ] não validado — roteiro de validação; ainda não foi rodado de ponta a ponta neste repositório

## A ideia central (por que desconfiar do resultado é correto)
O livro é explícito: dois pixels da mesma área em datas diferentes quase nunca
têm o mesmo valor — e a maior parte dessa diferença **não é mudança real na
superfície**. Vem de variação de ângulo solar, atmosfera, calibração do sensor
e fenologia (estação do ano). Um sistema de detecção de mudança sério é, antes
de tudo, um sistema que separa mudança verdadeira desses "ruídos radiométricos".
Ou seja: as preocupações típicas (luz, nuvem, ângulo do satélite, polígono
errado) são EXATAMENTE a lista de desafios que o livro enumera.

## Os 4 fatores de erro (o livro chama de "Challenges", p.224)

### 1. Desalinhamento geométrico (co-registro) — "polígonos errados"
O erro mais fundamental. Se as duas imagens não estão alinhadas pixel a pixel,
todo pixel deslocado vira falsa mudança — pior nas bordas de alto contraste
(telhado/rua, mata/campo). Mesmo desvio de sub-pixel gera artefato sistemático.
- Mitigação: co-registro preciso antes de comparar. No GEE, produtos Sentinel-2
  SR já vêm co-registrados razoavelmente, mas não é perfeito. [domínio] Dá para
  medir o deslocamento por correlação cruzada e alinhar.

### 2. Atmosfera e iluminação — "interferência de luz" e "ângulo do satélite"
Diferenças de neblina, sombra de nuvem, **ângulo de elevação solar** e
**geometria de visada** (o ângulo do satélite) mudam o valor do pixel sem
nenhuma mudança no solo.
- Mitigação (livro): (a) correção atmosférica — usar refletância de superfície
  (SR), não número digital cru; (b) normalização radiométrica relativa entre as
  duas datas (ajustar uma imagem à outra usando alvos estáveis). [domínio] Para
  ângulo de visada, correção de BRDF; comparar cenas de órbita/ângulo parecidos.

### 3. Variação sazonal / fenológica — a maior armadilha de janelas curtas
Floresta no verão é espectralmente muito diferente da mesma floresta no inverno;
lavoura muda com o ciclo de plantio. Isso cria diferença que NÃO é a mudança de
interesse.
- Mitigação (livro): (a) comparar imagens da MESMA estação em anos diferentes;
  (b) usar índices espectrais menos sensíveis à fenologia. É exatamente por isso
  que uma comparação maio→junho deve ser lida como provavelmente
  sazonal, não desmatamento.

### 4. Pixel misto e resolução — construção pequena some
Num pixel Landsat de 30 m com telhado + quintal + rua misturados, uma casa nova
dilui no sinal e não é detectada. Resolução mais fina (Sentinel 10 m, ou
submétrico) resolve, mas aumenta volume de dados e sensibilidade a
desalinhamento (item 1).

## Formas de VALIDAR (do mais barato ao mais forte)

### A. Concordância entre métodos independentes
Rodar mais de um método e cruzar — onde concordam, a confiança dispara; onde só
um acusa, é candidato a falso positivo. Há peças conhecidas para
isso, cada uma com um viés diferente:
- Differencing de NDVI (livro, p.224)
- Change Vector Analysis / CVA (livro, p.225)
- Similaridade de embeddings AlphaEarth (nota geoai-embeddings-gee-alphaearth)
- Transição de classe MapBiomas (nota brasil-mapbiomas-prodes-deter)
- [domínio] Deep learning siamês / ChangeStar (livro cap.12.5) como árbitro
Num teste real, MapBiomas × AlphaEarth quase não concordaram — sinal
saudável de que cada um pega coisa diferente, e que "dupla confirmação" filtra
muito falso positivo.

### B. Verdade de campo / referência de alta resolução
O padrão-ouro. Pegar N pontos apontados como "mudou", conferir num dado
independente e mais fino (imagem submétrica, foto aérea, visita, Street View) e
contar acertos/erros. É o que alimenta a matriz de confusão (item C).

### C. Matriz de confusão (livro p.119-121) e por que não o Kappa [domínio]
Métrica formal de acurácia temática:
- Monta-se: linhas = realidade (mudou / não mudou), colunas = o que o modelo
  disse. Diagonal = acertos.
- Precisão do usuário e do produtor por classe, acurácia global e, para área,
  a estimativa com intervalo de confiança (Olofsson et al. 2014).
- O **Kappa** ainda aparece em muito relatório, mas a literatura atual o
  desaconselha (Pontius & Millones 2011): não acrescenta nada à matriz e
  confunde. Se for exigido, informe, mas não decida por ele.
- Trade-off do limiar: baixar o limiar detecta mais (mais falso positivo); subir
  detecta menos (perde mudança real). A escolha depende do custo de cada erro —
  para fiscalização, falso negativo costuma ser mais caro.

### D. Sensor independente [domínio]
Refazer com outro sensor e ver se bate:
- Landsat (30 m) × Sentinel-2 (10 m) — fontes ópticas independentes.
- Radar SAR (Sentinel-1) × óptico — o radar ATRAVESSA nuvem e independe de luz
  solar, então elimina de uma vez os erros de nuvem/iluminação/ângulo solar.
  Concordância óptico+radar é uma das validações mais fortes que existem.

### E. Série temporal longa em vez de bitemporal (livro p.223, "gradual changes")
Comparar só 2 datas embute todo o ruído daquelas 2 cenas. Usar uma série (vários
meses/anos) e olhar a tendência separa mudança persistente de variação pontual —
o livro recomenda isso explicitamente para mudança gradual.

## Checklist prático (copie para o seu projeto)
- [ ] Refletância de superfície (S2 SR) — item 2
- [ ] Máscara de nuvem QA60 + mediana de várias cenas — reduz nuvem/sombra
- [ ] Máscara de faixa costeira, se houver costa — remove falso positivo de maré
- [ ] Dois métodos combinados (NDVI diff + CVA)
- [ ] Comparar mesma estação em anos diferentes (mitiga fenologia — item 3)
- [ ] Cruzar com AlphaEarth/MapBiomas na mesma janela (item A)
- [ ] Validar N pontos com imagem de alta resolução (item B/C)
- [ ] Cross-check com Sentinel-1 SAR (item D)
- [ ] Normalização radiométrica relativa entre as duas datas (item 2)

## Conclusão honesta
Um número bitemporal de 2 meses é uma TRIAGEM exploratória, não um laudo. As preocupações
de sempre (luz, nuvem, ângulo, polígono) são reais e têm nome técnico no livro.
Para virar informação defensável, o caminho é: (1) mesma estação entre anos,
(2) concordância de 2-3 métodos independentes, (3) validação de pontos com
referência de alta resolução gerando matriz de confusão e área com intervalo de confiança, e idealmente
(4) um cruzamento com radar SAR, que zera de uma vez os erros de nuvem e luz.
