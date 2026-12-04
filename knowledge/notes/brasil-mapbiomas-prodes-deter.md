# Datasets brasileiros de referência: MapBiomas, PRODES e DETER
Fonte: conhecimento de domínio além dos 3 livros de referência (nenhum deles cobre datasets
brasileiros). IDs de asset NÃO conferidos contra o catálogo — verificar antes de usar.

[ ] não validado — testar rodando (e conferir IDs/versões atuais no catálogo GEE)

## Por que isso importa
O Hansen Global Forest Change (muito usado em scripts de exemplo) é global e genérico: "perda de
cobertura de árvore" sem distinguir tipo de vegetação nem legalidade. No Brasil, prefeituras,
órgãos ambientais, pesquisadores e relatórios técnicos usam os datasets nacionais como
referência. Quem faz sensoriamento remoto no Brasil precisa conhecer os três abaixo.

## Os três datasets

### MapBiomas — uso e cobertura do solo, todo o Brasil, anual desde 1985
- O padrão-ouro para "o que existe em cada pixel" no Brasil: dezenas de classes
  (formação florestal, pastagem, agricultura, área urbanizada, etc.), 30m, série desde 1985.
- Disponível direto no GEE como asset público (procurar "MapBiomas Collection" no catálogo —
  a coleção muda de número/ID a cada ano; conferir a mais recente no site mapbiomas.org).
- Uso típico: comparar a classe de um pixel entre dois anos (ex.: "formação
  florestal" → "área urbanizada" = forte candidato a construção nova; → "pastagem" =
  candidato a desmatamento). Substitui/complementa o Random Forest próprio quando a
  pergunta é uso do solo genérico — não faz sentido treinar classificador do zero para
  algo que o MapBiomas já entrega validado.

### PRODES (INPE) — taxa oficial de desmatamento
- O número OFICIAL do governo brasileiro para desmatamento por corte raso, anual. Nasceu na
  Amazônia Legal e hoje cobre **todos os biomas**: Amazônia, Cerrado, Mata Atlântica,
  Caatinga, Pampa e Pantanal (há também o mosaico "PRODES Brasil"). É a referência citada em
  política pública e imprensa.
- Dados abertos via TerraBrasilis (terrabrasilis.dpi.inpe.br/downloads); também há espelhos no GEE.
- Uso: quando alguém pergunta "quanto desmatou", o número que se espera ver bater é o do
  PRODES, não o do Hansen. As metodologias diferem: a área mínima mapeada do PRODES muda de
  bioma para bioma (na Amazônia, historicamente 6,25 ha); conferir na documentação do bioma.

### DETER (INPE) — alertas quase em tempo real
- Alertas de desmatamento/degradação em dias (não anual), usados para fiscalização.
  Menos precisos que PRODES, mas rápidos — é o sistema que dispara operação de campo.
- Cobre só **Amazônia e Cerrado**.
- Lição de método: o desenho do DETER (alerta rápido → verificação) serve para qualquer
  detecção de mudança, como construção irregular: triagem automática frequente e análise
  fina só nas áreas sinalizadas (a mesma lógica da triagem com embeddings da nota
  [geoai-embeddings-gee-alphaearth.md](geoai-embeddings-gee-alphaearth.md)).

## Limitações regionais relevantes
- O DETER cobre só Amazônia e Cerrado. O PRODES cobre todos os biomas, inclusive a Mata
  Atlântica (bioma de Florianópolis/SC). (Corrigido em 2026-12-04: uma versão anterior
  desta nota dizia que o PRODES não cobria a Mata Atlântica. A página de downloads do
  TerraBrasilis lista "PRODES (Desmatamento)" para Mata Atlântica, Caatinga, Pampa e Pantanal.)
- Para a Mata Atlântica há ainda o Atlas da SOS Mata Atlântica (com o INPE). O MapBiomas
  cobre todos os biomas e continua sendo o mais útil para uso e cobertura do solo em geral.

## Próximo passo prático quando for usar
1. Buscar "MapBiomas" no catálogo do GEE e anotar o ID da coleção mais recente.
2. Escrever script headless comparando classe MapBiomas entre dois anos num município.
3. Cruzar as áreas "mudou de classe" com uma triagem por embeddings (AlphaEarth): onde os
   dois concordam, a confiança da detecção é bem maior.
