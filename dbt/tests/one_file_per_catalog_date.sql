-- Two files for one date would count every book twice
select catalog_date
from {{ ref('silver_listings') }}
group by catalog_date
having count(distinct source_file) > 1
