"""Project-wide settings for the ingestion pipeline."""

TICKERS = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]

# Free tier allows 8 requests per minute. One request every 8 seconds stays safely under that.
REQUEST_DELAY_SECONDS = 8