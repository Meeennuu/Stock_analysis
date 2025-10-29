from dotenv import load_dotenv
import os
from tavily import TavilyClient

load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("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"))

def n_a(symbol):
    query = f"{symbol} stock market latest news"
    response = tavily_client.search(query=query)
    return response
