# Bouquiniste

*Named after the secondhand booksellers along the Seine, who manage without a data pipeline.*

Every month, a secondhand bookshop emails its entire catalog as one big Excel file: around 55,000 titles, and not a single ID, ISBN or price. This project turns those files into a clean database, tracks what changes from month to month, and will include an app to search and browse the catalog.

## Planned architecture

```
Gmail -> Cloud Storage -> Parquet -> BigQuery -> dbt -> Streamlit
         (original file)             (bronze)    (silver, gold)
```

| Part | Tool |
|---|---|
| Ingestion | Python, Gmail API |
| Storage and warehouse | Google Cloud Storage, BigQuery |
| Transformation | dbt |
| Orchestration | Dagster, run as a Cloud Run job |
| Infrastructure | Terraform |
| App | Streamlit, later FastAPI and Postgres |

## The fun parts

- **Books have no ID.** Matching them between files comes down to author, title, publisher and some optimism.
- **The year won't sit still.** It changes when copies come and go, so it can't identify a book.
- **Books vanish without explanation.** Sold? Or just a tidied-up duplicate? The file won't say.

More oddities in the [data profile](docs/data-profile.md).

## Setup

You'll need [uv](https://docs.astral.sh/uv/) and [pre-commit](https://pre-commit.com/).

```
uv sync
pre-commit install
uv run pytest
```

## Data

The real files are private and stay out of this repo. Any books you find in the tests are made up.
