import streamlit as st
import requests
import pandas as pd
import yfinance as yf
from alpha_vantage.timeseries import TimeSeries

# ========== CONFIG ==========
ALPHA_API_KEY = "4SPHVQMUKK32FT9C"  # Replace with your Alpha Vantage key
NEWS_API_KEY = "0ee098a493f748ae8cbdf299d2983cd0"  # Replace with your NewsAPI key

ts = TimeSeries(key=ALPHA_API_KEY, output_format='pandas')

# ========== FUNCTIONS ==========

def get_company_symbol(company_name):
    """Fetch symbol via Yahoo Finance API."""
    try:
        headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
        url = f"https://query2.finance.yahoo.com/v1/finance/search?q={company_name}"
        r = requests.get(url, headers=headers, timeout=10)
        data = r.json()
        
        if "quotes" in data and len(data["quotes"]) > 0:
            symbol = data["quotes"][0]["symbol"]

            # ✅ Quick fix: handle special case for Mahindra
            if company_name.lower() in ["mahindra", "mahindra & mahindra"]:
                symbol = "M&M.NS"

            return symbol
    except Exception as e:
        print("Error fetching symbol:", e)
        return None

    # 🧩 Fallback for Indian companies
    indian_suffixes = [".NS", ".BSE"]
    for suffix in indian_suffixes:
        test_symbol = company_name.upper().replace(" ", "") + suffix
        ticker = yf.Ticker(test_symbol)
        hist = ticker.history(period="1d")
        if not hist.empty:
            return test_symbol

    return None


def get_stock_data(company_name):
    symbol = get_company_symbol(company_name)
    if not symbol:
        return None, f"❌ Couldn't find any stock data for '{company_name}'."
    
    try:
        stock = yf.Ticker(symbol)
        hist = stock.history(period="5d")

        # 🧩 Check if enough data is returned
        if hist.empty or len(hist) < 2:
            return None, f"⚠️ No recent stock data found for '{company_name}' ({symbol})."

        latest = hist["Close"].iloc[-1]
        prev = hist["Close"].iloc[-2]
        change = round(((latest - prev) / prev) * 100, 2)

        return {
            "company": company_name.title(),
            "ticker": symbol,
            "latest_close": latest,
            "previous_close": prev,
            "change_percent": change
        }, None

    except Exception as e:
        return None, f"⚠️ Error fetching stock data: {e}"


def get_news_sentiment(company_name):
    """Fetch top 3 news and detect sentiment."""
    try:
        url = f"https://newsapi.org/v2/everything?q={company_name}&sortBy=publishedAt&apiKey={NEWS_API_KEY}"
        r = requests.get(url)
        articles = r.json().get("articles", [])[:3]
        headlines = [a["title"] for a in articles if "title" in a]
        sentiment = "Positive" if any(
            kw in " ".join(headlines).lower() for kw in ["gain", "rise", "record", "growth", "surge"]
        ) else "Negative" if any(
            kw in " ".join(headlines).lower() for kw in ["fall", "drop", "decline", "loss"]
        ) else "Neutral"
        return headlines, sentiment
    except:
        return [], "Neutral"


def generate_analysis(data, headlines, sentiment):
    change = data["change_percent"]
    recommendation = "Buy" if change > 1.5 and sentiment == "Positive" else "Sell" if change < -1.5 else "Hold"

    news_section = "- " + "\n- ".join(headlines) if headlines else "No major news found."

    return f"""
**📊 Company & Ticker:** {data['company']} ({data['ticker']})

**💹 Latest Close:** ₹{data['latest_close']:.2f}  
**Previous Close:** ₹{data['previous_close']:.2f}  
**Change:** {data['change_percent']}%

**📰 Top News:**  
{news_section}

**💬 Sentiment:** {sentiment}

**💡 Recommendation:** {recommendation}
"""


# ========== STREAMLIT UI ==========

st.title("💬 AI Stock Chatbot")
st.caption("Ask me about any company's stock performance and latest news.")

if "messages" not in st.session_state:
    st.session_state.messages = []

user_input = st.chat_input("Type a company name...")

if user_input:
    with st.spinner("Analyzing..."):
        data, error = get_stock_data(user_input)
        if error:
            st.session_state.messages.append({"role": "assistant", "content": error})
        else:
            headlines, sentiment = get_news_sentiment(user_input)
            analysis = generate_analysis(data, headlines, sentiment)
            st.session_state.messages.append({"role": "assistant", "content": analysis})
    st.session_state.messages.append({"role": "user", "content": user_input})

# Display chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
