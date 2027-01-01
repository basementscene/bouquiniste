-- The app must show exactly the copies in the latest catalog
{{ config(meta={'dagster': {'ref': {'name': 'gold_titles'}}}) }}

with latest as (
    select
        count(distinct title_id) as titles,
        sum(quantity) as copies
    from {{ ref('silver_listings') }}
    where catalog_date = (select max(catalog_date) from {{ ref('silver_listings') }})
),

listed as (
    select
        count(*) as titles,
        sum(quantity) as copies
    from {{ ref('gold_titles') }}
    where is_listed
)

select *
from latest
cross join listed
where latest.titles != listed.titles or latest.copies != listed.copies
