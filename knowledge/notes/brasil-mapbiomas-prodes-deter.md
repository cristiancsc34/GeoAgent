# Datasets brasileiros de referência: MapBiomas, PRODES e DETER
Fonte: conhecimento de domínio além dos 3 livros de referência (nenhum deles cobre datasets
brasileiros). IDs de asset NÃO conferidos contra o catálogo — verificar antes de usar.

[ ] não validado — testar rodando (e conferir IDs/versões atuais no catálogo GEE)

## Por que isso importa
O Hansen Global Forest Change (muito usado em scripts de exemplo) é global e genérico: "perda de
cobertura de árvore" sem distinguir tipo de vegetação nem legalidade. Para trabalhar com
clientes brasileiros — prefeituras, órgãos ambientais, propriedades rurais — os datasets
nacionais são a referência que o cliente conhece e que relatórios técnicos citam. Quem
oferece serviço de sensoriamento remoto no Brasil precisa saber os três abaixo.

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
- O número OFICIAL do governo brasileiro para desmatamento por corte raso na Amazônia
  Legal e Cerrado, anual. É a referência citada em política pública e imprensa.
- Dados abertos via TerraBrasilis (terrabrasilis.dpi.inpe.br); também há espelhos no GEE.
- Uso: quando o cliente pergunta "quanto desmatou", o número que ele espera ver bater é o
  do PRODES, não o do Hansen (metodologias diferem: PRODES = corte raso ≥ 6,25 ha).

### DETER (INPE) — alertas quase em tempo real
- Alertas de desmatamento/degradação em dias (não anual), usados para fiscalização.
  Menos precisos que PRODES, mas rápidos — é o sistema que dispara operação de campo.
- Uso prático: o conceito do DETER (alerta rápido → verificação) é exatamente o modelo
  de produto de "detecção de construção irregular": triagem automática frequente + análise
  fina só nas áreas sinalizadas (mesma lógica da triagem AlphaEarth já validada).

## Limitações regionais relevantes
- PRODES/DETER cobrem Amazônia e Cerrado — NÃO cobrem Mata Atlântica (bioma de
  Florianópolis/SC). Para Mata Atlântica, a referência é o Atlas da SOS Mata Atlântica
  (com INPE) e o próprio MapBiomas (que cobre todos os biomas).
- Ou seja, para Florianópolis: MapBiomas é o dataset brasileiro mais útil;
  PRODES/DETER entram se o projeto expandir para Amazônia/Cerrado.

## Próximo passo prático quando for usar
1. Buscar "MapBiomas" no catálogo do GEE e anotar o ID da coleção mais recente.
2. Escrever script headless comparando classe MapBiomas entre dois anos num município.
3. Cruzar as áreas "mudou de classe" com a triagem AlphaEarth — onde os dois concordam,
   a confiança da detecção é bem maior.
