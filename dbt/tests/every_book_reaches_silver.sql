-- Dagster needs to be told which model a test belongs to when it reads more than one table
{{ config(meta={'dagster': {'ref': {'name': 'silver_listings'}}}) }}

select
    bronze.source_file,
    bronze.source_row
from {{ source('bronze', 'listings') }} as bronze
left join {{ ref('silver_listings') }} as silver using (source_file, source_row)
where
    silver.source_file is null
    and regexp_contains(
        concat(ifnull(bronze.author, ''), ifnull(bronze.title, ''), ifnull(bronze.publisher, '')),
        r'[\pL\pN]'
    )
