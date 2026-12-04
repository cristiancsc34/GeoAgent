# InSAR — medir deformação de terreno por radar

[x] fontes verificadas — cada número conferido na fonte; as medições de coerência foram rodadas no Earth Engine; o experimento de banda L da seção 5 continua não validado

> Levantamento de 01/10/2026. 13 agentes, 89 itens, 90 limitações e 135 números
> verificados, com verificação adversarial em cima de cada afirmação.
> Medições de coerência rodadas no Earth Engine (conta de serviço própria);
> catálogos ASF e Copernicus consultados ao vivo.
>
> `[ ] não validado — testar rodando`: o experimento da seção 5 (medir coerência
> de banda L nos GUNW do NISAR sobre as encostas de Floripa) ainda NÃO foi feito.
> É a lacuna que nenhuma literatura preencheu.
>
> Cotas, preços e status de missão mudam. Reconfira na fonte oficial antes de
> usar qualquer número em proposta ou relatório.

---

# Medir terreno se movendo milímetro a milímetro por InSAR: o que você precisa de verdade

Pergunta de partida: dá para medir deformação de encosta em Florianópolis por InSAR, só com Earth Engine e um PC Windows? Resposta curta: **não, não com o que está montado hoje — mas o que falta não é computador, nem software, nem dinheiro. É sinal de radar.** O que falta é físico, e isso muda o plano inteiro.

---

## 1. A verdade sobre o terreno

**O número que decide tudo: a coerência da Mata Atlântica densa em Florianópolis é 0,05.**

Dois termos antes de seguir:

- **InSAR** (interferometria de radar) compara a *fase* da onda de radar entre duas passagens do satélite. A fase é a posição exata da crista da onda — se o chão afundou 1 cm entre as duas passagens, a onda volta deslocada e você lê esse centímetro. É assim que se mede milímetro.
- **Coerência** é o quanto a fase das duas imagens ainda se parece, numa escala de 0 a 1. Se a superfície mudou de *forma* entre as passagens, a fase vira ruído e não há medida nenhuma. O que importa é isto: a coerência não é "qualidade do processamento", é **presença ou ausência de informação**. Não existe software que recupere fase perdida.

A medição foi rodada no Earth Engine, via conta de serviço, no dataset global de coerência Sentinel-1 (Kellndorfer et al., *Scientific Data* 2022). Polígono do município de Florianópolis usado na medição: 43.836 ha. (A malha municipal oficial do IBGE mede 67.484 ha porque inclui as águas das baías Norte e Sul; conferido em 2026-12-04. As porcentagens abaixo são sobre o polígono da medição.)

| Alvo | Coerência mediana (12 dias, VV) |
|---|---|
| Mata densa em declive > 20° (7.342 ha) | **0,05** |
| Área construída (7.233 ha) | **0,52** (verão local) / **0,57** (inverno local) |

A referência científica do que é "utilizável" está em Wei & Sandwell (2010, IEEE TGRS), que li no PDF original: *"correlation of 0.5 marks a signal-to-noise ratio (SNR) of 1"* — coerência 0,5 é o ponto onde o sinal iguala o ruído. **0,05 é dez vezes abaixo disso.** Não é coerência baixa que exige cuidado. É ruído.

O modelo de decaimento do mesmo dataset explica por quê: na mata, a coerência cai a 1/e em **tau = 2,29 dias** (verão local) a 2,61 dias. A revisita real do satélite sobre Florianópolis é de **12 dias** — cinco constantes de tempo. O sinal morre várias vezes antes da próxima passagem. A coerência de longo prazo (rho) na mata é 0,0442; o artigo de referência dá rho = 0,03 para floresta tropical no Gabão e 0,65 para área urbana de Tóquio. A encosta de Florianópolis está na faixa da floresta tropical, como esperado.

**E a área que tem coerência é exatamente a área errada.** Reproduzi as frações: 22,0% do município tem coerência de 12 dias ≥ 0,3. A declividade **mediana** onde a coerência ≥ 0,3 é de **1,87°** — é a cidade plana. Onde a coerência < 0,1, a declividade mediana é **13,38°** — são as encostas. Dos 9.647 ha com coerência ≥ 0,3, cerca de 6.618 ha são classe "construído". Mata com declive > 25°, que é onde o deslizamento ocorre: 3.058 ha, todos cegos.

Traduzindo sem rodeio: **o Sentinel-1 mede bem onde não há risco de deslizamento e é cego onde há.**

### Três limitações do sítio que se somam a isso

**Geometria única.** Consultei dois catálogos independentes (API da ASF e OData do Copernicus) no ponto −48,55 / −27,60. Das 241 a 244 cenas Sentinel-1 IW SLC de 2015 a setembro de 2026, **100% são da trilha 126, descendente**. Zero ascendentes em onze anos. Consequência: você mede apenas a projeção do movimento na linha de visada do radar, não separa vertical de horizontal, e as encostas voltadas para o lado errado ficam em sombra ou *layover* (sobreposição) — estruturalmente invisíveis, sem solução de software.

**Buraco de três anos no arquivo.** Cenas SLC por ano sobre Florianópolis, reproduzido em ambos os catálogos: 2015=17, 2016=28, 2017=31, 2018=30, 2019=31, 2020=30, 2021=30, **2022=0, 2023=1, 2024=0**, 2025=19, 2026=27. Duas lacunas medidas ao dia: 630 dias (18/12/2021 a 09/09/2023) e 582 dias (09/09/2023 a 13/04/2025). Descobri a causa olhando a plataforma de cada cena: aquela trilha era operada essencialmente pelo **Sentinel-1B** (160 das 241 cenas), que falhou em 23/12/2021. O Sentinel-1A quase nunca adquiriu ali. Hoje são Sentinel-1C (41 cenas) e Sentinel-1D (3). Isso é um risco estrutural a declarar em qualquer relatório: a continuidade da série depende de **um satélite por vez** naquela trilha. E não existe série contínua 2015→hoje; aquele vão não se atravessa com extrapolação.

**Cadência de 12 dias, não 6.** Das 44 datas desde 13/04/2025, 35 dos 43 intervalos são de exatamente 12 dias. A revisita nominal de 6 dias da constelação Sentinel-1C+1D existe, mas não ali. Encontrei 3 cenas do Sentinel-1D sobre Florianópolis (03/05, 08/06 e 20/06/2026) e elas **cessaram**. Um detalhe que muda projeto: em **Joinville** (−48,85 / −26,30) o 6 dias é real — 16 cenas entre julho e setembro de 2026, alternando S1C e S1D a cada 6 dias exatos. Mapeei a fronteira sul dessa cobertura: existe até ~26,45° S e desaparece em 26,50° S. Então "o Brasil tem 12 dias" é falso; **Florianópolis** tem 12 dias. Reconfira isso a cada trimestre, é uma consulta de catálogo de dois minutos.

### Onde o InSAR em banda C funciona de fato, em Santa Catarina

1. **Alvos construídos** — telhados, muros de arrimo, taludes de corte, pavimento de estrada, edificações na encosta. Mas atenção: a mediana urbana também é modesta (0,52 no cálculo por município; numa janela menor do centro deu 0,07 a 0,08 de mediana com 35-37% dos pixels acima de 0,3). Prometa **"alvos pontuais coerentes"**, nunca "mapa contínuo da cidade".
2. **Rocha exposta e afloramento.**
3. **Cortes de estrada e obras de arte** — serra do Rio do Rastro, SC-390, acessos, contenções.
4. **Refletores de canto instalados** — estrutura metálica triédrica que cria um alvo artificial brilhante e estável onde a vegetação impediria qualquer medida. Confirmei um artigo de 2026 em *Remote Sensing of Environment*: policarbonato alveolar de 10 mm revestido com fita de alumínio ficou **igualmente visível** ao Sentinel-1 que o refletor de alumínio maciço, sendo ~94% mais barato e ~71% mais leve (a preços da Irlanda; valor em reais **não verificado**). E um refletor desses instalado em deslizamento ativo gerou pixels altamente coerentes e série temporal correlacionada com medidas de campo. É a saída real em terreno vegetado — e é trabalho de campo, não de computador.

### Uma correção importante, para você não exagerar no pessimismo

O artigo mais citado contra o InSAR em trópico vegetado (Réunion, *Earth Surface Dynamics* 11:451, 2023) na verdade conclui o **contrário** do que circula. Eu li o PDF: os autores escrevem que *"the InSAR signal is coherent over the study area, which was not expected given the densely vegetated tropical area"*, e atribuem isso justamente à repetição curta de 12 dias do Sentinel-1 contra os 24-36 dias das missões antigas. O limite deles não foi perda total de coerência: foi um **piso de ruído de ±2 cm/ano**, com a frase literal *"we were unable to capture very slow ground motions (< 2 cm yr⁻¹)"*. Ressalva que agrava o caso: eles usaram modo **stripmap**, de resolução mais fina que o IW disponível sobre Florianópolis. Então 2 cm/ano é **cenário otimista** para a Serra do Mar em IW, não um piso garantido.

E a literatura local **não** diz que não há nada para medir. Li o PDF do SIGESP sobre os deslizamentos translacionais rasos da Serra do Mar: ele descreve o mecanismo (translacional raso, encostas retilíneas, a partir de 35-40° de declividade, deflagrado por chuvas acima de ~100 mm/dia após 3-4 dias de saturação) **e descreve rastejo** dos solos superficiais, com "intensidade quase nula no trecho convexo da crista" e **"intensidade máxima de rastejo ao longo do trecho retilíneo da vertente"** — exatamente onde a ruptura ocorre. O artigo **não dá a taxa** desse rastejo. Ninguém mediu. Se esse rastejo supera o piso de ruído do InSAR em banda C sob Mata Atlântica é uma **pergunta aberta**, não um não. É aí, e só aí, que está uma contribuição possível.

---

## 2. O que falta, item por item

### Contas (faça hoje, é grátis e leva 20 minutos)

| Item | O que é | Custo | Windows? |
|---|---|---|---|
| **NASA Earthdata Login** — urs.earthdata.nasa.gov/users/new | Chave mestra: abre Sentinel-1 SLC na ASF, NISAR, ALOS, o HyP3 e o OpenScienceLab | Grátis | Cadastro no navegador. Campo "Affiliation" é obrigatório, mas "Other" resolve — não exige vínculo acadêmico. Senha mínima de 12 caracteres |
| **Copernicus Data Space (CDSE)** — dataspace.copernicus.eu | Via europeia para Sentinel-1 SLC e órbitas | Grátis. Cotas: 12 TB por janela de 30 dias, OData 50.000 requisições/mês | Sim |

A **busca** nos dois catálogos não exige login nenhum — fiz dezenas de consultas anônimas neste trabalho. Só o download exige conta.

### Dados

| Item | O que é | Custo / tamanho medido | Windows? |
|---|---|---|---|
| **Sentinel-1 IW SLC** | O único produto Sentinel-1 que carrega a fase. O GRD que você usa no GEE descartou a fase, sem volta | Grátis. Cena medida: ~4,45-4,67 GB no catálogo da ASF, 7,87-8,02 GB no do CDSE (convenções diferentes). 40 cenas = 180 a 320 GB **só de entrada** | Download nativo |
| **Copernicus DEM GLO-30** | Modelo de elevação. O InSAR precisa dele para remover a topografia da fase; em encosta de 35-40° o erro do DEM é amplificado | Grátis e **anônimo** — as cinco tiles que cobrem Florianópolis foram testadas por HTTP sem conta AWS: S28/W049 (22,7 MB), S27/W049 (20,0 MB), S28/W050 (45,3 MB), S27/W050 (45,7 MB), S26/W049 (33,6 MB), todas HTTP 200 | Sim, é só raster |
| **Órbitas precisas (AUX_POEORB)** | Sem elas a fase fica com rampas de órbita | Grátis, bucket s1-orbits da AWS, sem conta. **Latência de 20 dias** (requisito oficial da ESA) — isso é um problema de produto, não de código: se o cliente quer saber o que houve esta semana, a órbita precisa chega em três semanas | `sentineleof` é Python puro, roda nativo |
| **NISAR GUNW** (banda L, interferograma já desenrolado) | Ver seção 5 | Grátis. 24 granulos sobre Florianópolis, 1,28 a 2,28 GiB cada | **Sim, nativo** — HDF5, abre com h5py/rasterio/QGIS |

### Software — aqui está a parede

Testado numa máquina Windows 11 com Python 3.12 (não é leitura de documentação):

| Item | Roda no Windows 11 / Python 3.12? |
|---|---|
| `asf-search` 14.0.3 | **Sim**, instalado e funcionando no teste |
| `hyp3-sdk` 7.7.8 | **Sim** — instalei por pip e importei com sucesso no Python 3.12.10, sem WSL, sem compilador. É `noarch` no conda-forge |
| `rasterio` 1.5.2, `numpy` 2.5.1 | **Sim**, já instalados |
| **SNAP 14.0.0** (ESA) + **SNAPHU 1.4.2** | **Sim, nativo.** Único pacote InSAR livre com instalador .exe. Grátis, ~1 GB. RAM, confirmado no fórum oficial pela equipe da ESA: 8 GB para começar, 16 GB recomendado, *"para algumas operações, por exemplo processamento SAR, sugere-se 32 GB ou mais"*. O SNAPHU se instala pelo próprio SNAP em Tools → Manage External Tools, **não** mexendo no PATH |
| **MintPy 1.6.4** (série temporal) | **FALHOU AQUI.** Rodei `pip install mintpy` num ambiente limpo: o build de `pygrib` e `pysolid` aborta com *"Microsoft Visual C++ 14.0 or greater is required"*. Não há wheel para Windows. No conda-forge **não existe build win-64**. A doc oficial diz "experimental on Windows (may have bugs)" — na máquina de teste, não instalou. Note quais pacotes quebraram: `pygrib` é o leitor do ERA5 (correção atmosférica) e `pysolid` é a maré terrestre |
| **ISCE2 / ISCE3** | **Não existe para Windows.** A receita do conda-forge do ISCE2 tem a linha literal `skip: true  # [win or py>312]`. O ISCE3 dá 404 no PyPI e no conda-forge só tem linux e macOS |
| GMTSAR, StaMPS, LiCSBAS, SARvey, InSARLite | Não, todos Linux/WSL. StaMPS ainda exige MATLAB (pago) e sua última release é de **agosto de 2018** |
| **ENVI SARscape 6.3** | Sim, nativo, mas **pago** e a NV5 não publica preço — peça cotação formal, não cite valor de blog |

### Máquina

Um PC comum serve para **pedir e analisar**. Não serve para **processar localmente**: SLC de 8 GB, dez etapas intermediárias, 16-32 GB de RAM, centenas de GB em SSD. E os dois pacotes que fariam a série temporal (MintPy, ISCE2) não existem para Windows nativo.

### Os dois contornos gratuitos para isso

- **ASF HyP3** — a ASF processa o interferograma na nuvem da NASA e você baixa GeoTIFF pronto. O sistema operacional deixa de importar.
- **ASF OpenScienceLab / OpenSARLab** — JupyterHub gratuito da ASF, ao lado do arquivo de dados. Verifiquei no repositório oficial `ASFOpenSARlab/opensarlab-envs`: existem ambientes prontos `osl_mintpy_env.yaml`, `isce2_insar.yml`, `isce3_rtc_env.yml`. A página diz *"Signing up is free and includes access to ASF's OpenSARLab"*. **Não confirmado:** os limites de CPU, RAM, disco e timeout do tier gratuito não estão publicados em nenhuma página oficial que li — descubra ao se cadastrar.

---

## 3. Os dois caminhos

### Caminho A — nuvem (ASF HyP3)

Você envia os IDs de duas cenas Sentinel-1, a ASF processa e devolve: coerência, fase enrolada e desenrolada, amplitude, *connected components*, vetores de visada, DEM e máscara de água.

Custos conferidos linha por linha na página oficial hoje: **8.000 créditos/mês grátis**. E aqui está o detalhe que quase todo mundo erra:

- `InSAR` de cena cheia, 80 m de pixel: **10 créditos** por par
- `Burst InSAR` (bursts individuais), 80 m, 1 a 4 pares: **1 crédito**
- `Burst InSAR`, **20 m de pixel**, 1 par: **1 crédito**

Ou seja: o caminho barato é **10x mais barato** e entrega pixel de 20 m em vez de 80 m. **Comece pelo Burst InSAR, não pelo InSAR de cena cheia.** Atenção ao escalonamento não linear: a 20 m, 2 pares custam 5 créditos e 15 pares custam 110.

Nomenclatura que engana: "20x4 looks" = 160 m de **resolução** com 80 m de **pixel**. "5x1 looks" = 40 m de resolução com 20 m de pixel. Pixel pequeno não é resolução fina.

- Tempo até o primeiro resultado: **uma tarde**, pelo ASF Vertex, sem escrever código.
- Entrega: interferograma por par. **Não** entrega série temporal.
- Limite confirmado: *"These services are currently only available for Sentinel-1 datasets"* — o HyP3 **não** processa banda L. Não prometa isso.

### Caminho B — completo (série temporal)

Pilha de interferogramas → MintPy → mapa de velocidade em mm/ano e série temporal por ponto. O MintPy lê HyP3 nativamente (verifiquei no código-fonte: `prep_hyp3.py` suporta `INSAR_ISCE_BURST`, `INSAR_ISCE_MULTI_BURST` e `INSAR_GAMMA`; e existem também `prep_snap.py` e `prep_nisar.py`).

- Tempo: **1 a 2 semanas** só para montar o ambiente e ver o primeiro resultado, no WSL2 ou no OpenSARLab. Entender o arquivo `.cfg` do `smallbaselineApp`: 1 a 2 semanas de estudo. Sua máquina não roda o MintPy por pip, testado.
- Custo: zero em dinheiro.
- Entrega: o único produto que se pode chamar de "monitoramento".

### Alternativa europeia (anotar, não usar ainda)

O CDSE lançou em 22/05/2026 o processo openEO `sentinel1_sar_interferogram`, com processamento a nível de burst, saída em EPSG:4326 e compatibilidade declarada com o MintPy. **Risco alto para uso em produção:** o custo em créditos de um job InSAR não está publicado, a doc diz literalmente *"the conversion factor from resource usage to credits is subject to change"*, e os 10.000 créditos/mês aparecem na página de cotas rotulados como **"Temporary Boost"**. Não construa serviço em cima disso agora.

### Recomendação

**Caminho A, e só o A, por enquanto.** Não porque o B seja difícil — porque, enquanto a coerência da encosta for 0,05, montar o MintPy é construir uma fábrica para processar ar. O HyP3 custa uma tarde e responde a única pergunta que importa: *há coerência neste sítio específico?* Se a resposta for não, você economizou dois meses. Se for sim em alvos construídos, **então** vale o Caminho B — e aí faça no OpenSARLab, não no Windows.

---

## 4. Precisão: o que dá para prometer

**Em alvo bom (construído, rocha, refletor):**
- Precisão de uma medida isolada: **5 a 6 mm** — Intrieri et al. 2019, *Scientific Reports*, confirmado literalmente: *"Both PSInSAR and SqueeSAR can achieve an accuracy of about 5-6 mm for single measurement, with a geocoding error of few meters"*.
- Velocidade de longo prazo: desvio-padrão de ~**1 mm/ano** com 40 a 60 imagens (Casu/Manzo/Lanari, SBAS); deslocamento na série de 5 a 10 mm. Ressalva: o número vem de conjuntos ERS, não de 2026 — vale a ordem de grandeza.
- Validado contra campo: **9 a 10 mm/ano** de desvio contra GNSS e 8 mm/ano contra nivelamento (*Remote Sensing* 13:4800). **Contexto que muda a leitura:** é subsidência urbana, com taxas de −97 a +8 mm/ano, e o próprio artigo diz que o erro relativo fica abaixo de 20% apenas onde o afundamento passa de −15 mm/ano. É o **melhor caso**, não o de encosta vegetada.

**Em encosta vegetada:** o piso realista é da ordem de **2 cm/ano** (Réunion, e lá era stripmap, portanto otimista para IW). E o InSAR **subestimou 20%**: InSAR = 0,8 × GNSS, medido no mesmo artigo.

**Quanto tempo de série antes do dado valer algo:** **2 a 5 anos.** Mud Creek precisou de 800 dias para caracterizar o movimento sazonal; Xinmo usou 45 imagens em 2,7 anos. Com 12 dias de cadência, 40 imagens = 16 meses e 60 = 24 meses — e o arquivo útil sobre Florianópolis começa em 13/04/2025, com 44 a 46 cenas acumuladas. **Está no limiar inferior, e só.** Menos de um ano não distingue encosta instável de chuva sazonal.

**Fontes de erro, uma linha cada:**
- **Decorrelação temporal** — a mata muda de forma entre passagens e a fase vira ruído; é o erro dominante em encosta de mata e não tem mitigação.
- **Atraso troposférico** — o vapor d'água atrasa a onda e, como se correlaciona com a topografia, aparece exatamente como "a encosta está se movendo"; Fattahi & Amelung (2015) mediram amplitude anual de ~10 cm, equivalente a viés de ~24 cm na linha de visada entre duas épocas, caindo a ~2 mm/ano em 100 km após correção com ERA-Interim. Ressalva: aquele estudo é na borda ocidental da placa indiana, não em litoral subtropical úmido — que o clima de Florianópolis seja pior é **plausível, não verificado**.
- **Erro de DEM** — Kim, Lu, Qu & Hu (2015), verbatim: *"imprecise DEM can induce significant artifacts in InSAR imagery, which is a formidable obstacle in precise tracking of landslide motions"*; em encosta íngreme o erro é amplificado, e DEM desatualizado gera artefato justamente onde a topografia mudou.
- **Geometria** — você mede uma única componente, a projeção na linha de visada; a órbita é quase polar, então movimento norte-sul é praticamente invisível, e com uma só geometria não há decomposição.
- **Sombra e layover** — partes da encosta simplesmente não têm dado; confirmado em dois terrenos íngremes diferentes (Oso: *"made subtle shadow over the head scarp, causing the loss of useful observations"* — a escarpa de topo é onde a ruptura começa; Réunion: *"the Sentinel-1 ascending mode is less adapted in CdS due to shadow and layover effects"*).
- **Aliasing de fase** — a fase é ambígua acima de meio comprimento de onda; o guia do HyP3 confirma 5,6 cm de comprimento de onda e 2,8 cm por franja, e a USGS afirma que movimento acima de ~2,8 cm por par entre aquisições destrói a coerência. A 12 dias isso dá teto de ~85 cm/ano. Em Mud Creek, verbatim: *"severe phase aliasing problems in the last 100 days before failure"* — o InSAR falhou exatamente na fase de aceleração.
- **Erro de órbita** — menor que 0,5 mm/ano em 100 km com órbitas precisas, confirmado; é o menor dos problemas.
- **Amplificação na decomposição** — Brumadinho: com apenas ~13° de diferença entre duas trilhas, 2 mm de acurácia na linha de visada se tornam 4 mm no vertical e 6 mm no leste-oeste. Combinar geometrias melhora a visibilidade e **piora** o número final.

**O que NÃO prometer, com número:** previsão de deslizamento. Zeng et al. 2024, *Engineering Geology* 342:107771, título real *"Can satellite InSAR innovate the way of large landslide early warning?"*: de **30 casos, 11 (36,67%)** tiveram o sinal de aceleração capturado pelo InSAR e **8 (26,67%)** deram dado suficiente para prever o tempo da ruptura. Dois de cada três não avisaram — **e isso em grandes deslizamentos profundos, o caso favorável.** O caso de Florianópolis é o desfavorável: Intrieri et al. 2019 diz, literalmente, que rupturas frágeis podem não ser registradas pela rapidez da transição ao colapso, e *"the same limitation applies to shallow landslide types that are activated in the aftermath of a sudden external trigger (e.g. debris flows)"* — que é exatamente a classe de Florianópolis.

E mesmo quando funciona, o aviso não é estável. Brumadinho, numa barragem nua com coerência ótima: o artigo diz que a previsão correta *"was initially possible as early as 44 days before the collapse, but then not when the next [observação chegou]"*, voltando a ser possível só a partir de 20 dias antes. **Um alarme que liga e desliga não é produto.**

---

## 5. Existe atalho? Resposta direta

**Mapa de deformação pronto cobrindo Florianópolis: não existe. Testei seis portas, todas fechadas.**

| Produto | Resultado |
|---|---|
| **EGMS** (European Ground Motion Service) | Pan-europeu. O limite sul do bloco europeu é 27,60° **norte**; Florianópolis está a 27,6° **sul**. Releases atuais: 2019-2023 e 2020-2024 |
| **LiCSAR / LiCSBAS** (COMET, Leeds) | Baixei o `frames.json`: 2.638 frames no mundo, **zero** na órbita 126D, a única sobre a cidade. O frame mais oriental nessa latitude está a ~320 km a oeste. Foco declarado: cinturão Alpino-Himalaio |
| **OPERA DISP-S1** (NASA) | `cmr-hits = 0`. Fiz o teste de controle: a mesma consulta sobre Los Angeles dá **1.152** granulos. O produto funciona, só não cobre o Brasil |
| **ARIA S1 GUNW** | `cmr-hits = 0` |
| **SENTINEL-1_INTERFEROGRAMS** | `cmr-hits = 0` |
| **COMET Subsidence Portal** | 99 regiões, **exclusivamente no Irã** |
| **Microsoft Planetary Computer** | Baixei o catálogo STAC: 138 coleções, duas com "sentinel-1" (GRD e RTC), **zero com SLC**. Sem SLC não há fase. Descarte |
| **CGGMS** (extensão global do EGMS) | Roteiro em literatura científica. Sem portal, sem data. Não planeje nada em cima |
| **INPE / CEMADEN / SGB** | Nenhum produto operacional de deformação. O CEMADEN monitora **chuva** (mais de 3.800 pluviômetros automáticos, resolução de 10 minutos, expansão do Novo PAC para 1.295 municípios, com Santa Catarina liderando as incorporações) |

### O atalho que de fato existe: NISAR GUNW em banda L

O **NISAR** (NASA-ISRO, lançado 30/07/2025) usa banda L, comprimento de onda de ~24 cm contra 5,6 cm do Sentinel-1. Onda mais longa penetra o dossel e espalha em troncos e galhos em vez do topo das folhas — exatamente o gargalo aqui. O **GUNW** é o interferograma **já desenrolado e geocodificado**, feito pela própria missão: você não processa nada.

Consultei o CMR da NASA ao vivo. Sobre Florianópolis: **24 granulos GUNW**, em **quatro geometrias** (track 074 ascendente = 7, 002 ascendente = 6, 024 descendente = 6, 125 descendente = 5), de 19/06/2026 a 23/09/2026, arquivos de 1,28 a 2,28 GiB. **Lê nativo no Windows** com h5py/rasterio/QGIS — nada de WSL para olhar o dado. E o PNG geocodificado de triagem (2,53 MB) foi **baixado anonimamente, sem Earthdata Login**.

**Inversão de conclusão que vale ouro:** em Sentinel-1, a Serra do Mar paulista é muito melhor servida que Florianópolis. Em NISAR é o contrário — consultei os três sítios: **Florianópolis = 24 granulos, Petrópolis = 18, Serra do Mar/SP = 13.** Em banda L, Florianópolis é o melhor servido dos três.

**Agora as cinco ressalvas honestas, porque isto não é a bala de prata:**

1. **A fase desenrolada vem a 80 m de posting.** Só a fase enrolada e a coerência têm camadas a 20 m. O NISAR resolve o problema de **coerência**, não o de **resolução**. Uma encosta urbana de 100 a 300 m em Floripa são poucos pixels a 80 m.
2. **Banda L é ~4x menos sensível por milímetro.** Cada franja equivale a ~12 cm de deslocamento, contra ~2,8 cm da banda C. Ganha coerência, perde precisão.
3. **Ionosfera.** O produto traz uma camada de *ionospheric phase screen* (não aplicada aos dados por padrão) justamente porque banda L sofre muito com ionosfera, e o Brasil está em latitude baixa — a pior faixa. Atenuante: a ASF diz que os produtos PROVISIONAL *"generally meet radiometric and geolocation requirements in lower-latitude areas where ionospheric variability is low"*, e Florianópolis, a 27,6°, está nessa faixa favorável.
4. **O arquivo tem ~3,2 meses.** E dentro dele há um **buraco permanente de instrumento** declarado pela ASF entre 2026-07-27T22:03:25Z e 2026-08-10T00:55:27Z — o salto de 24 dias aparece sozinho em todas as quatro geometrias. Com 5 a 7 épocas por geometria e cadência irregular (há pares de 24 e um de 36 dias), **não se estima velocidade em mm/ano.**
5. **Maturidade.** Os produtos são PROVISIONAL (calibrados, validados num conjunto limitado de sítios); os VALIDATED e a campanha de reprocessamento são esperados no Q4 2026. **Não assine laudo sobre produto PROVISIONAL sem ressalva**, e não misture granulos BETA com PROVISIONAL — a ASF avisa que usam versões diferentes de software. (Sobre Florianópolis não há granulos BETA: consultei, dão 0.)

**E banda L também não é mágica.** Wei & Sandwell (2010), na fonte primária: tempo de descorrelação em floresta **maior que 2 anos** em banda L contra **menos de 6 meses** em banda C — ganho enorme. Mas o mesmo artigo registra que **todas** as amostras sobre floresta ficam **abaixo** da linha crítica de 0,5, **inclusive em banda L**. E o 0,27 citado para floresta é de um interferograma *winter-to-winter*, mesma estação — melhor caso, não caso típico. Além disso, é floresta temperada da Califórnia, não Mata Atlântica úmida com dossel de 20-30 m. **Coerência de banda L medida sobre Mata Atlântica densa: não existe número publicado. Eu procurei e não achei.** É exatamente essa a lacuna.

**Portanto o primeiro experimento, e ele custa zero:** baixe os GUNW de Florianópolis e **meça a camada de coerência em banda L sobre as encostas de mata**. Um a dois dias de trabalho, no Windows, sem instalar nada pesado. Se der 0,3 ou mais onde a banda C dá 0,05, é um resultado que **ninguém publicou** e um ângulo técnico real. Se der 0,08, a questão fica encerrada com dado próprio em dois dias em vez de dois meses.

### Dois becos a não entrar

- **ALOS-2 / PALSAR-2 L1.1 grátis:** a liberação para desastres é explicitamente *"limited to non-commercial purposes, such as public use by governments and local authorities, and research use by universities"*. Isso **inviabiliza** para serviço pago. Para comercial, é compra via PASCO, sem preço público.
- **PlanetScope** (o que salvou o caso Mud Creek, a 3 m): o programa Education & Research exige vínculo com universidade credenciada, e-mail institucional, proposta com 2-4 semanas de análise, é **explicitamente não comercial** e as imagens têm **30 dias de atraso**. Quem trabalha fora de universidade não é elegível, e o atraso sozinho mata qualquer uso de aviso. O tier pago de pesquisa é US$ 15.000/ano.

---

## 6. Veredito

**Não como próximo passo. Sim como experimento de dois dias.**

Monitorar deslizamento por InSAR em encosta de Mata Atlântica densa é prometer o que a física não entrega: coerência 0,05 contra um limiar crítico de 0,5, uma única geometria descendente em onze anos, 12 dias de cadência, buraco de três anos no arquivo, 46 cenas úteis acumuladas e um piso de ruído da ordem de 2 cm/ano em cenário otimista.

Aprender a cadeia inteira de InSAR é um projeto de 6 a 12 meses. Para quem já roda headless detecção de mudança por amplitude, NDVI, uso do solo e altura de dossel, é desvio de rota.

O que faz sentido, nesta ordem:

1. **Dois dias, custo zero:** medir a coerência real de banda L nos 24 GUNW do NISAR sobre as encostas de Florianópolis. É a lacuna científica que a literatura não preenche, roda no Windows, e o PNG de triagem baixa sem conta.
2. **Avaliação de viabilidade InSAR por sítio:** mapa de coerência mediana (cite o ano-base 2019-2020 do dataset, é um retrato de um ano, não climatologia), mapa de sombra e layover a partir do Copernicus DEM e da geometria da trilha 126, índice de sensibilidade da encosta à linha de visada, e checagem de se o sítio cai na faixa de 6 dias do Sentinel-1D. Roda em segundos no Earth Engine e é o primeiro passo legítimo de qualquer estudo de InSAR.
3. **Se for aprender a cadeia completa, aponte para Cubatão, não para Florianópolis.** Confirmei: 525 cenas IW SLC desde 2015, **nenhuma lacuna acima de 100 dias em onze anos**, e 73 dos 86 intervalos recentes de exatamente 6 dias. (Correção ao que circula: Cubatão também tem **geometria única** — 525 de 525 na trilha 53 descendente. A vantagem de SP é cadência e continuidade, não geometria.)
4. **Não prometa "medimos sua encosta milímetro a milímetro".** O que é defensável: inventário de encostas com rastejo lento detectável, priorização de áreas para instrumentação de campo, e monitoramento de **alvos pontuais coerentes** — taludes de corte, muros de arrimo, estradas, edificações. O que mede encosta sob mata de verdade é inclinômetro, piezômetro, marco GNSS, radar terrestre GB-InSAR apontado para o talude e LiDAR por drone. O InSAR orbital entra como triagem regional e monitoramento de alvo artificial. Dito assim, é defensável diante da Defesa Civil, do SGB e de uma consultoria geotécnica. Dito como alarme de deslizamento, não é.

Contexto institucional: a expansão da rede de pluviômetros do CEMADEN pelo Novo PAC tem Santa Catarina como o estado com mais municípios incorporados. Monitoramento de risco geo-hidrológico é área ativa no estado, e triagem por satélite e detecção de mudança entram como insumo para geotecnia e Defesa Civil.
