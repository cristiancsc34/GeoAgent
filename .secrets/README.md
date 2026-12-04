# .secrets/ — onde guardar suas chaves

Esta pasta existe para indicar **o caminho**. Ela vem vazia: nenhuma chave
está neste repositório, e tudo o que você colocar aqui é ignorado pelo git
(veja o `.gitignore`). Só este README é versionado.

## Earth Engine

Salve o JSON da sua conta de serviço com este nome:

```
.secrets/ee-key.json
```

Pronto. `conectar()` encontra o arquivo sozinho e lê o ID do projeto de dentro
dele (campo `project_id`). Se o projeto registrado no Earth Engine for outro,
defina a variável `EE_PROJECT`.

Prefere guardar a chave fora do repositório? Defina `EE_KEY_PATH` com o caminho
do arquivo; ela tem prioridade sobre esta pasta.

Como conseguir a chave e as outras APIs: [knowledge/como-obter-acesso-apis.md](../knowledge/como-obter-acesso-apis.md).

## Regras

- Nunca cole o conteúdo de uma chave em issue, pull request, chat ou print.
- Antes de cada commit, confira com `git status` que nada desta pasta aparece
  além deste README.
- Vazou uma chave? Apague-a no Google Cloud (IAM → Contas de serviço → Chaves)
  e gere outra. Apagar o arquivo do git não basta: o histórico guarda tudo.

---

*English: put your Earth Engine service-account key at `.secrets/ee-key.json`.
Everything in this folder except this README is git-ignored.*
