with prices as (

    select * from {{ ref('stg_stock_prices') }}

),

with_previous as (

    select
        *,
        lag(close_price) over (
            partition by symbol
            order by trade_date
        ) as prev_close_price
    from prices

)

select
    symbol,
    trade_date,
    open_price,
    high_price,
    low_price,
    close_price,
    volume,
    prev_close_price,
    round(close_price / prev_close_price - 1, 6) as daily_return,
    case
        when count(*) over w20 = 20 then round(avg(close_price) over w20, 6)
    end as ma_20d
from with_previous
window w20 as (
    partition by symbol
    order by trade_date
    rows between 19 preceding and current row
)