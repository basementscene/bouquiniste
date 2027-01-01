with cleaned as (
    select
        {{ clean_text('author') }} as author,
        {{ clean_text("replace(title, '\"', '')") }} as title,
        {{ clean_text('publisher') }} as publisher,
        safe_cast(regexp_extract(trim(year), r'^[0-9]{4}$') as int64) as year,
        year as year_original,
        {{ clean_text('themes') }} as themes,
        safe_cast(quantity as int64) as quantity,
        quantity as quantity_original,
        {{ month_to_date('month_added') }} as month_added,
        source_file,
        source_row,
        catalog_date,
        sent_date,
        loaded_at
    from {{ source('bronze', 'listings') }}
)

select
    {{ title_id() }} as title_id,
    *
from cleaned
-- Rows with no book only have a quantity: probably arrivals not catalogued yet
where coalesce(author, title, publisher) is not null
