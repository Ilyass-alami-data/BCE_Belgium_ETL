select
  enterprise_type,
  count(*) as nb_enterprises,
  round(100.0 * count(*) / sum(count(*)) over (), 1) as pct
from {{ source('bce', 'dim_enterprise') }}
group by enterprise_type
