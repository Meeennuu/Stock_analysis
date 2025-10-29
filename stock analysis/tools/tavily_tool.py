from tavily import TavilyClient
import os

tavily = TavilyClient(api_key=os.getenv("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"))

def fetch_stock_news(symbol):
    results = tavily.search(f"latest financial news about {symbol}", max_results=3)
    return [r["content"] for r in results["results"]]
