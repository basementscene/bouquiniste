"""What Dagster runs, and when."""

from pathlib import Path

import dagster as dg
from dagster_dbt import DagsterDbtTranslator, DbtCliResource, DbtProject, dbt_assets

from bouquiniste.bronze import load_new_catalogs
from bouquiniste.landing import land_inbox

dbt_project = DbtProject(project_dir=Path(__file__).parents[2] / "dbt")
dbt_project.prepare_if_dev()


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


class ModelNames(DagsterDbtTranslator):
    def get_asset_key(self, dbt_resource_props) -> dg.AssetKey:
        # The default adds the dataset, which gives silver/silver_listings
        if dbt_resource_props["resource_type"] == "model":
            return dg.AssetKey(dbt_resource_props["name"])
        return super().get_asset_key(dbt_resource_props)


@dbt_assets(manifest=dbt_project.manifest_path, dagster_dbt_translator=ModelNames())
def dbt_models(context: dg.AssetExecutionContext, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()


weekly = dg.ScheduleDefinition(
    name="weekly_catalogs",
    target=[raw_catalogs, bronze_listings, dbt_models],
    cron_schedule="0 8 * * 1",
    execution_timezone="Europe/Lisbon",
    default_status=dg.DefaultScheduleStatus.RUNNING,
)

defs = dg.Definitions(
    assets=[raw_catalogs, bronze_listings, dbt_models],
    schedules=[weekly],
    resources={"dbt": DbtCliResource(project_dir=dbt_project)},
)
