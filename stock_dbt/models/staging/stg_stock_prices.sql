select
    symbol,
    trade_date,
    open   as open_price,
    high   as high_price,
    low    as low_price,
    close  as close_price,
    volume,
    loaded_at
from {{ source('raw', 'stock_prices') }}