import yfinance as yf
import requests
from bs4 import BeautifulSoup

def get_symbol(company_name: str):
    """
    Auto-search Yahoo Finance for the given company name
    and return the most likely ticker symbol.
    """
    query = company_name.replace(" ", "+")
    url = f"https://finance.yahoo.com/lookup?s={query}"
    headers = {"User-Agent": "Mozilla/5.0"}

    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print("⚠️ Yahoo Finance search failed.")
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    first_result = soup.select_one("td[data-test='quoteLink'] a")

    if first_result:
        return first_result.text.strip()
    else:
        print(f"⚠️ No symbol found for '{company_name}'.")
        return None


def d_a(company_name: str):
    """
    Fetch stock data (latest 3 days) for the company.
    Automatically detects ticker using Yahoo Finance search.
    """
    symbol = get_symbol(company_name)
    if not symbol:
        print(f"❌ Unable to find ticker for '{company_name}'.")
        return None

    print(f"🔎 Found ticker: {symbol}")
    ticker = yf.Ticker(symbol)
    df = ticker.history(period="7d")

    if df.empty:
        print(f"⚠️ No recent stock data found for '{symbol}'.")
        return None

    print(f"✅ Showing last 3 days of {symbol} stock data:")
    return df.tail(3).to_dict()
