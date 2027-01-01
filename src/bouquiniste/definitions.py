"""What Dagster runs, and when."""

import dagster as dg

from bouquiniste.bronze import load_new_catalogs
from bouquiniste.landing import land_inbox


@dg.asset(group_name="raw")
def raw_catalogs(context: dg.AssetExecutionContext) -> dg.MaterializeResult:
    """The shop's original Excel files, stored in the raw bucket."""
    counts = land_inbox(context.log.info, allow_browser=False)
    # The good files are already stored, so failing here only draws attention to the bad ones
    if counts["errors"]:
        raise dg.Failure(f"{counts['errors']} file(s) with errors", metadata=dict(counts))
    return dg.MaterializeResult(metadata=dict(counts))


@dg.asset(group_name="bronze", deps=[raw_catalogs])
def bronze_listings(context: dg.AssetExecutionContext) -> dg.MaterializeResult:
    """Every row of every catalog, as text, in BigQuery."""
    return dg.MaterializeResult(metadata=dict(load_new_catalogs(context.log.info)))


weekly = dg.ScheduleDefinition(
    name="weekly_catalogs",
    target=[raw_catalogs, bronze_listings],
    cron_schedule="0 8 * * 1",
    execution_timezone="Europe/Lisbon",
    default_status=dg.DefaultScheduleStatus.RUNNING,
)

defs = dg.Definitions(assets=[raw_catalogs, bronze_listings], schedules=[weekly])
