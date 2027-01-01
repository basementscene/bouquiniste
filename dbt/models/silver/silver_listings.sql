select
    author,
    title,
    publisher,
    year,
    themes,
    safe_cast(quantity as int64) as quantity,
    quantity as quantity_original,
    month_added,
    source_file,
    source_row,
    catalog_date,
    sent_date,
    loaded_at
from {{ source('bronze', 'listings') }}
