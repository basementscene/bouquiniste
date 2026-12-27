# Bouquiniste

Pipeline and catalog app for a secondhand bookshop's monthly Excel files.
Read `docs/data-profile.md` before touching anything that depends on the data.

## Commands
- Use `uv` for everything, never `pip`
- `uv run pytest`
- `uv run ruff check` and `uv run ruff format`

Run all of them after changing Python code. Work isn't finished until they pass.

## Keep it simple
- Make the smallest change that solves the issue. No unrelated refactoring.
- Build for what is needed now. No unused options, parameters or "just in case" code.
- Prefer plain functions. Use a class only when there is state to hold.
- Keep one source of truth for each rule, but wait for a third repetition before sharing similar code.
- When two solutions work, choose the one that is easier to explain.
- Ask before adding a dependency, a service or a new layer.

## Structure
- Pipeline logic lives in `src/bouquiniste/` as plain functions. The CLI and Dagster only call it.
- Keep decisions (dates, matching, cleaning) in functions that do no I/O, so they can be tested without mocks.

## Data rules
- Raw files are never changed or deleted. Everything else can be rebuilt from them.
- Every step is safe to run twice.
- Stop on unexpected data with a clear error. Never guess, and never hide an exception.
- Every row can be traced to its source file.
- Cleaning happens in dbt, not during ingestion.
- A title that disappears is "no longer listed", never "sold".

## Tests
- Test rules and edge cases, not libraries or trivial code.
- Each test should catch a specific mistake.
- Use invented data only.

## Style
- Comments explain why, not what. Skip docstrings that repeat the function name.
- Write docs in plain, short sentences.

## This repo is public
- Never commit or print real rows, the shop's name, email addresses, the GCP project ID or secrets.
- Settings go in `.env`, credentials in `secrets/`. Both are ignored by git.

## Git
- Leave commits and pushes to the user unless asked.
- Commit messages and PR titles are lowercase, without issue keys. Branch names start with the key, like `bou-9-add-ci`.
- One issue per PR, small enough to review in 10 minutes.
