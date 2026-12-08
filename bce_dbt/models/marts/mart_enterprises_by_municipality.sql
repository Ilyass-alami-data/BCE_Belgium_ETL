-- Number of distinct enterprises per municipality (Brussels-Capital)
select
    l.municipality_fr,
    l.region,
    count(distinct f.enterprise_number) as nb_enterprises
from {{ source('bce', 'fact_enterprise_activity') }} as f
join {{ source('bce', 'dim_location') }} as l
    on f.zipcode = l.zipcode
group by l.municipality_fr, l.region