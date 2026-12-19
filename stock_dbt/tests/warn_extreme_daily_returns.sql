{{ config(severity='warn') }}

select
    symbol,
    trade_date,
    daily_return
from {{ ref('fct_stock_daily') }}
where abs(daily_return) > 0.5