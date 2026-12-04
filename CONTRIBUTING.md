# Contributing

Thanks for helping. Portuguese or English are both fine for issues and pull requests.

## Opening an issue

- **Bug:** use the *Bug report* template. Include the command you ran, the full error, your OS and Python version. **Never paste your service-account key or its contents.**
- **Idea or new note:** use the *Feature request* template and say what problem it solves.
- New here? Look for issues labelled `good first issue`.

## Opening a pull request

1. Fork the repository and create a branch (`git checkout -b my-change`).
2. Install with the dev extras: `pip install -e ".[dev]"`.
3. Make the change. Keep it focused on one thing.
4. Run the checks:
   ```bash
   ruff check .
   pytest
   ```
5. If the change is visible to users, add a line under "Unreleased" in [CHANGELOG.md](CHANGELOG.md).
6. Open the PR. The template asks what changed and how you tested it. If you ran something against Earth Engine, say which area and what number came out.

## Rules for knowledge notes (`knowledge/notes/`)

- **Write in your own words. Never copy text from books, papers or paywalled PDFs.** Cite the source by title, author and page (for example: `Fonte: Qiusheng Wu, *GeoAI with Python* (2026), p. 223-236`). Short quotes from papers are fine when marked as quotes and attributed.
- Do not add PDFs or other copyrighted files to the repository.
- Every note starts with one of three status markers:
  - `[x] validado` — you ran it yourself; write the date and the result.
  - `[x] fontes verificadas` — every number was checked against the original publication, but the procedure was not run here.
  - `[ ] não validado — testar rodando` — described, not run or checked yet. When you validate it, change the marker and add the date and the result.
- Put the bad news first, with the number.
- Add a line for the new note in `knowledge/README.md`.

## Code

- Python 3.10+. Mark likely failure points with a `# QUEBRA:` comment (it means "this is where it usually breaks").
- No credentials, personal paths or project IDs in code. Configuration comes from `.secrets/` (git-ignored) or environment variables (`EE_KEY_PATH`, `EE_PROJECT`, `GEO_DATA_DIR`). Before committing, check with `git status` that nothing inside `.secrets/` except its README shows up.
- Tests in `tests/` must run offline and without Earth Engine credentials.

## Security

Found a security problem? Do not open a public issue; see [SECURITY.md](SECURITY.md).

## Code of Conduct

This project follows the [Contributor Covenant 2.1](CODE_OF_CONDUCT.md).
