with silver_data as (
    select * from {{ ref('stg_harga_komoditas') }}
)

select
    asset_id,
    date(last_updated_at) as date_key,
    unit,
    round(avg(price_usd), 2) as avg_price_usd,
    max(change_24h_pct) as max_change_24h_pct,
    count(*) as total_datapoints
from silver_data
group by 1, 2, 3