# Security policy

*Português abaixo.*

## Supported versions

| Version | Supported |
|---|---|
| 0.1.x | yes |

## Reporting a vulnerability

Please **do not open a public issue** for a security problem.

Use GitHub's private reporting instead: open the repository's **Security** tab and click **Report a vulnerability**. Only the maintainer sees the report. If that button is not available, open an issue that only says you have a security report and asks for a private channel. Leave the details out.

You should get an answer within 7 days.

## What counts

This package runs on your own machine and does not start a server. The realistic risks are:

- **Credential leaks**: code, docs or examples that could lead someone to commit or print an Earth Engine service-account key.
- **Untrusted input files**: KML/KMZ/shapefile/GeoJSON files received from third parties and read by `area_de_arquivo` / `area_ha_arquivo`.
- **Downloads**: boundary files fetched from IBGE and OpenStreetMap.

## If you leaked your own key

Deleting the file from the repository is not enough. Git keeps the history, and public repositories are scanned by bots within minutes.

1. In Google Cloud Console, go to **IAM & Admin → Service Accounts → (your account) → Keys** and **delete the leaked key**.
2. Create a new key and save it outside version control (`.secrets/ee-key.json` or `EE_KEY_PATH`).
3. Check the project's activity and billing for anything you did not do.

---

## Política de segurança (português)

**Não abra issue pública** para problema de segurança. Use a aba **Security → Report a vulnerability** do repositório (relato privado). Se o botão não aparecer, abra uma issue dizendo só que tem um relato de segurança e pedindo um canal privado, sem os detalhes. Resposta em até 7 dias.

**Vazou a sua chave?** Apagar o arquivo do git não basta: o histórico guarda tudo, e robôs varrem repositórios públicos em minutos. Apague a chave no Google Cloud (IAM → Contas de serviço → sua conta → Chaves), gere outra, guarde fora do git (`.secrets/ee-key.json` ou `EE_KEY_PATH`) e confira a atividade e o faturamento do projeto.
