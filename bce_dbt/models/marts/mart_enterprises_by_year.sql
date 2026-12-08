select
  start_year,
  count(*) as nb_created
from {{ source('bce', 'dim_enterprise') }}
where start_year >= 2010
group by start_year
