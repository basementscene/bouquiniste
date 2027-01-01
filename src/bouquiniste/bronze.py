"""Loading of stored catalogs into the bronze table, with every value as text."""

import io
import os
from collections import Counter
from collections.abc import Callable
from datetime import UTC, date, datetime

import pyarrow as pa
import pyarrow.parquet as pq
from google.api_core.exceptions import NotFound
from google.cloud import bigquery, storage
from python_calamine import CalamineWorkbook

from bouquiniste.landing import open_bucket, pipeline_credentials

COLUMNS = {
    "Autor": "author",
    "Título": "title",
    "Editora / Editor": "publisher",
    "Ano": "year",
    "Temas / Obs.": "themes",
    "Qte.": "quantity",
    "Data Introd.": "month_added",
}
HEADER = list(COLUMNS)
# The two oldest files (September and October 2024) are from before the shop recorded the month
OLD_HEADER = [*HEADER[:-1], ""]

SCHEMA = pa.schema(
    [
        *[(name, pa.string()) for name in COLUMNS.values()],
        ("source_file", pa.string()),
        ("source_row", pa.int64()),
        ("catalog_date", pa.date32()),
        ("sent_date", pa.date32()),
        ("loaded_at", pa.timestamp("us", tz="UTC")),
    ]
)


def load_new_catalogs(log: Callable[[str], None]) -> Counter:
    """Load every stored catalog that is not in the bronze table yet."""
    bucket = open_bucket(os.environ["RAW_BUCKET"], os.environ["PIPELINE_SERVICE_ACCOUNT"])
    project, dataset = os.environ["BRONZE_DATASET"].split(".")
    client = bigquery.Client(
        project=project,
        credentials=pipeline_credentials(os.environ["PIPELINE_SERVICE_ACCOUNT"], "bigquery"),
    )
    table = f"{project}.{dataset}.listings"
    loaded = loaded_files(client, table)
    counts = Counter(loaded=0, skipped=0, rows=0)
    for blob in bucket.list_blobs(prefix="catalogs/"):
        if blob.name in loaded:
            counts["skipped"] += 1
            continue
        rows = load_catalog(client, table, blob)
        log(f"loaded  {blob.name}  {rows} rows")
        counts.update(loaded=1, rows=rows)
    return counts


def loaded_files(client: bigquery.Client, table: str) -> set[str]:
    try:
        client.get_table(table)
    except NotFound:  # The first load creates the table
        return set()
    return {row.source_file for row in client.query(f"SELECT DISTINCT source_file FROM `{table}`")}


def load_catalog(client: bigquery.Client, table: str, blob: storage.Blob) -> int:
    """Load one file. BigQuery adds all of its rows or none."""
    try:
        listings = parse_rows(read_sheet(blob.download_as_bytes()))
    except ValueError as error:
        raise ValueError(f"{blob.name}: {error}") from error
    source = {
        "source_file": blob.name,
        "catalog_date": date.fromisoformat(blob.name.removeprefix("catalogs/")[:10]),
        "sent_date": date.fromisoformat(blob.metadata["sent"]),
        "loaded_at": datetime.now(UTC),
    }
    parquet = io.BytesIO()
    pq.write_table(pa.Table.from_pylist([row | source for row in listings], SCHEMA), parquet)
    config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
        time_partitioning=bigquery.TimePartitioning(type_="MONTH", field="catalog_date"),
    )
    client.load_table_from_file(parquet, table, rewind=True, job_config=config).result()
    return len(listings)


def read_sheet(content: bytes) -> list[list]:
    workbook = CalamineWorkbook.from_filelike(io.BytesIO(content))
    sheet = workbook.get_sheet_by_name("Sheet1", load_merged_cells=False)
    # Keep empty rows, so that row numbers match the ones shown in Excel
    return sheet.to_python(skip_empty_area=False)


def parse_rows(rows: list[list]) -> list[dict]:
    """Check the header and return each row that has any value, as text."""
    header, *body = [[to_text(cell) for cell in row] for row in rows]
    names = [name or "" for name in header[: len(HEADER)]]
    if names not in (HEADER, OLD_HEADER) or any(header[len(HEADER) :]):
        raise ValueError("the column names have changed")

    listings = []
    for number, row in enumerate(body, start=2):
        if any(row[len(HEADER) :]):
            raise ValueError(f"row {number} has a value outside the known columns")
        if any(row):
            values = dict(zip(COLUMNS.values(), row, strict=False))
            listings.append(values | {"source_row": number})
    if not listings:
        raise ValueError("the file has no rows")
    return listings


def to_text(cell: str | float) -> str | None:
    if cell == "":
        return None
    # Excel stores every number as a decimal, so the year 1966 arrives as 1966.0
    if isinstance(cell, float) and cell.is_integer():
        return str(int(cell))
    return str(cell)
