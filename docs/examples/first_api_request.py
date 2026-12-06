import os

import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("TWELVE_DATA_API_KEY")
if not api_key:
    raise RuntimeError("TWELVE_DATA_API_KEY was not found. Check your .env file.")

url = "https://api.twelvedata.com/time_series"
params = {
    "symbol": "AAPL",
    "interval": "1day",
    "outputsize": 5,
    "apikey": api_key,
}

response = requests.get(url, params=params, timeout=30)
response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

payload = response.json()

if payload.get("status") != "ok":
    raise RuntimeError(f"API error: {payload}")

print("Symbol:", payload["meta"]["symbol"])
print("Rows returned:", len(payload["values"]))

for row in payload["values"]:
    print(
        row["datetime"],
        float(row["open"]),
        float(row["high"]),
        float(row["low"]),
        float(row["close"]),
        int(row["volume"]),
    )