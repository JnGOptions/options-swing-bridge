from fastapi import FastAPI, HTTPException
import requests
import datetime

app = FastAPI()

POLYGON_API_KEY = "IRCHK0JX5_U6V3BjmcFt9PNbMkyVHFBo"

@app.get("/api/swing-data")
def get_swing_data(ticker: str):
    ticker = ticker.upper()
    
    # 1. Fetch Recent News from Polygon
    news_url = f"https://api.polygon.io/v2/reference/news?ticker={ticker}&limit=3&apiKey={POLYGON_API_KEY}"
    news_res = requests.get(news_url).json()
    headlines = [item.get("title") for item in news_res.get("results", [])]
    
    # 2. Fetch Options Snapshot / Volatility Data
    # We pull the last 30 days to calculate a basic IV Rank context
    end_date = datetime.date.today()
    start_date = end_date - datetime.timedelta(days=30)
    
    # Note: For advanced IV Rank, you query Polygon's technical indicators or options endpoints
    # To keep this example robust, we pull the stock's recent volatility context
    vol_url = f"https://api.polygon.io/v2/aggs/ticker/{ticker}/range/1/day/{start_date}/{end_date}?apiKey={POLYGON_API_KEY}"
    vol_res = requests.get(vol_url).json()
    
    # Calculate a simplified IV Rank based on historical close price volatility
    prices = [x.get("c") for x in vol_res.get("results", [])]
    if not prices:
        raise HTTPException(status_code=404, detail="Ticker data not found")
        
    current_price = prices[-1]
    high_price = max(prices)
    low_price = min(prices)
    
    # Mathematical calculation for price position relative to its monthly range
    price_rank = int(((current_price - low_price) / (high_price - low_price)) * 100) if high_price != low_price else 50
    
    # 3. Format the final payload for your Custom Gem
    return {
        "ticker": ticker,
        "current_price": current_price,
        "context_rank_30d": price_rank,
        "recent_catalysts": headlines if headlines else ["No recent major news found"]
    }
