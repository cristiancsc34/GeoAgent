---
name: pesquisa-profunda
description: Investiga a fundo um tema técnico novo de sensoriamento remoto ou GIS (sensor, dataset, método, ferramenta) com múltiplos ângulos em paralelo e verificação adversarial, mede o que der para medir no Earth Engine e arquiva o resultado como nota permanente em knowledge/notes/. Use quando perguntarem se algo é possível, o que falta para fazer algo, qual a melhor solução para um problema, ou pedirem para pesquisar/avaliar uma tecnologia. Use também antes de prometer a alguém uma capacidade que ainda não foi testada.
---

# Pesquisa profunda

O padrão de trabalho deste toolkit: pesquisa deste porte é a regra, não a
exceção, e o resultado fica no acervo.

O que distingue esta pesquisa de uma resposta comum: **ela termina com um número
medido e uma nota arquivada**, não com uma opinião bem escrita.

## Quando usar

- "Dá para fazer X?" / "O que eu preciso para X?" / "Qual a melhor forma de X?"
- Antes de prometer a alguém (cliente, orientador, chefe) uma capacidade que
  ainda não foi testada
- Quando aparece um sensor, dataset, missão ou ferramenta nova

## Passo 1 — Consultar o acervo antes de pesquisar fora

Nesta ordem, sempre:

1. `knowledge/README.md` — índice das notas. Já existe nota sobre o tema?
2. `knowledge/notes/*.md` — procedimento pronto; resolve na maioria dos casos.
3. `knowledge/indexes/*.md` — mapa tópico → página dos livros de referência.
   Se você tem o livro, leia **só a página indicada**
   (ex.: `pdftotext -f <p> -l <p+2> -layout livro.pdf -`). Os PDFs não estão
   neste repositório e não devem ser adicionados: são obras com direito autoral.

Se o acervo já responde, responda e pare. Não gaste pesquisa em pergunta resolvida.

## Passo 2 — Decompor em ângulos independentes

Monte de 4 a 6 ângulos que não se sobrepõem e rode cada um num agente separado
(em paralelo, se a sua ferramenta permitir). Os ângulos que costumam render em
sensoriamento remoto:

| Ângulo | Pergunta |
|---|---|
| **Dado** | Onde baixar, grátis ou não, cobertura do Brasil, revisita, tamanho |
| **Processamento em nuvem** | Dá para fazer sem instalar nada? Qual a cota grátis? |
| **Software local** | Roda no Windows nativo ou exige WSL/Linux? RAM, disco |
| **Produto pronto** | Já existe alguém entregando isso processado? Cobre o Brasil? |
| **Limite físico** | O que a física impede, com número. É o ângulo mais importante |
| **Precisão e casos reais** | Que erro se obtém de verdade, e onde o método já falhou |

Perguntas de mercado trocam esses ângulos por: quem já oferece o serviço,
demanda real, custo das ferramentas e licenças de uso dos dados.

## Passo 3 — Verificação adversarial obrigatória

Cada ângulo passa por um segundo agente cuja tarefa é **derrubar** o primeiro,
não confirmar. A verificação de um ângulo pode começar assim que ele termina.

O verificador tem que conferir especificamente:

- As URLs abrem e são oficiais
- Cotas, preços e limites conferem com a página de **hoje**, não com blog antigo
- Requisito de sistema operacional — é erro comum afirmar que roda no Windows
  quando só roda em Linux
- Números de precisão têm fonte científica, não otimismo de divulgação
- Status operacional **real** de missão nova, não o planejado

Regra: na dúvida, marca como não confirmado. Pouco e certo vale mais que muito
e duvidoso.

## Passo 4 — Medir, não só ler

Sempre que der para medir com o que já está montado, **meça**. O Earth Engine
headless deste toolkit:

```python
from geo_claude_toolkit.gee_helpers import conectar
conectar()  # acha .secrets/ee-key.json (ou EE_KEY_PATH) e o projeto de dentro da chave
```

Um número medido na área real vale mais que dez artigos. Foi assim que o
levantamento de InSAR (`knowledge/notes/insar-deformacao-terreno.md`) descobriu
que a coerência da Mata Atlântica em Florianópolis é 0,05 contra um limiar
crítico de 0,5 — nenhum artigo diria isso sobre aquela encosta específica.

A chave da conta de serviço fica em `.secrets/ee-key.json` (ignorada pelo git)
ou no caminho de `EE_KEY_PATH`. Referencie o caminho, **nunca abra nem imprima
o arquivo**.

## Passo 5 — Escrever para quem vai usar

Assuma que o leitor pode não ser programador. Explique termo técnico na
primeira vez que aparecer, em uma frase, sem tratá-lo como incapaz.

- **A má notícia vem primeiro.** Se o método não funciona no terreno em
  questão, isso é a primeira linha, com o número. Não enterre no meio.
- Sem emoji.
- Nada que não esteja verificado. Onde não confirmou, escreva "não confirmado".
- Termine com um veredito honesto: vale a pena ou é desvio de rota?

## Passo 6 — Arquivar, indexar, versionar

Sem este passo a pesquisa se perde e foi desperdício.

1. Gravar em `knowledge/notes/<tema>.md`, com cabeçalho dizendo a data,
   quantos agentes/itens/números foram verificados, e o que foi medido de fato.
2. Marcar o que não foi testado como `[ ] não validado — testar rodando`.
   Ao validar depois, trocar por `[x] validado` com data e resultado.
3. Acrescentar a linha no `knowledge/README.md`.
4. Fazer commit. Nota nova é contribuição bem-vinda (ver `CONTRIBUTING.md`).

## Armadilhas já conhecidas

- **Dataset descontinuado**: o Hansen muda de ID todo ano. Se aparecer aviso de
  deprecation, atualize o ID antes de confiar no número.
- **Repo clonado traz `.git` próprio**: vira submódulo vazio no commit. Apague
  o `.git` aninhado antes de versionar.
- **`.gitignore` aninhado esconde conteúdo**: confira `git status --ignored`
  depois de subir.
- **Não transcrever livro nem PDF** — direito autoral. Sempre reescrever com
  palavras próprias e citar título, autor e página.
