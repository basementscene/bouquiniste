with listings as (
    select
        *,
        min(catalog_date) over (partition by title_id) as first_listed,
        max(catalog_date) over (partition by title_id) as last_listed
    from {{ ref('silver_listings') }}
)

select
    title_id,
    -- Rows with the same ID only differ in capitals, accents or punctuation
    min(author) as author,
    min(title) as title,
    min(publisher) as publisher,
    string_agg(distinct year_original, ' / ' order by year_original) as years,
    string_agg(distinct themes, ' / ' order by themes) as themes,
    sum(quantity) as quantity,
    min(month_added) as month_added,
    first_listed,
    last_listed,
    last_listed = (select max(catalog_date) from {{ ref('silver_listings') }}) as is_listed
from listings
where catalog_date = last_listed
group by title_id, first_listed, last_listed
