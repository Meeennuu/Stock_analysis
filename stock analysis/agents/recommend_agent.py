import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get API key from environment variable
api_key = os.getenv("GOOGLE_API_KEY")  # ✅ key name only, not the actual key
if not api_key:
    raise ValueError("❌ GOOGLE_API_KEY not found. Please check your .env file.")

# Configure Google Gemini API
genai.configure(api_key=api_key)

def r_a(symbol, stock_data, news_data):
    model = genai.GenerativeModel("models/gemini-2.5-flash")

    prompt = f"""
    Analyze the stock performance for {symbol}.
    Stock data: {stock_data}
    News data: {news_data}
    Provide an investment recommendation (Buy / Hold / Sell) with reasoning.
    """

    response = model.generate_content(prompt)
    return response.text
