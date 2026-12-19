select
    symbol,
    trade_date,
    count(*) as n
from {{ ref('fct_stock_daily') }}
group by symbol, trade_date
having count(*) > 1