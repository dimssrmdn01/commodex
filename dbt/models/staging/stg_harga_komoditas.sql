with raw_data as (
    select * from {{ source('bronze', 'bronze_harga_komoditas') }}
),

deduped as (
    select
        *,
        row_number() over (
            partition by asset_id, last_updated_timestamp
            order by ingested_at desc
        ) as rn
    from raw_data
)

select
    asset_id,
    name as asset_name,
    category,
    exchange,
    unit,
    currency_unit,
    price::numeric as price_usd,
    change_24h::numeric as change_24h_abs,
    round(
        (change_24h::numeric / nullif(price::numeric - change_24h::numeric, 0)) * 100,
        4
    ) as change_24h_pct,
    volume::bigint as volume,
    to_timestamp(last_updated_timestamp) as last_updated_at,
    ingested_at::timestamp as ingested_at
from deduped
where rn = 1