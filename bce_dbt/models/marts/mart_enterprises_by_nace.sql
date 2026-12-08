select
    n.sector,
    n.nace_code,
    n.nace_label_fr,
    count(distinct f.enterprise_number) as nb_enterprises
from {{ source('bce', 'fact_enterprise_activity') }} as f 
join {{ source('bce', 'dim_nace') }} as n
    on f.nace_code = n.nace_code
group by n.sector, n.nace_code, n.nace_label_fr
