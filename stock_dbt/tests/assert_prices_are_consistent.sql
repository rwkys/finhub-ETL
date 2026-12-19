select *
from {{ ref('stg_stock_prices') }}
where high_price < low_price
   or open_price  > high_price
   or open_price  < low_price
   or close_price > high_price
   or close_price < low_price