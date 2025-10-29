import os
from dotenv import load_dotenv
from typing import TypedDict
from langgraph.graph import StateGraph, END

# Import your agents
from agents.data_agent import d_a
from agents.news_agent import n_a
from agents.recommend_agent import r_a

# Load environment variables
load_dotenv()


# Define the state schema (required by LangGraph)
class StockState(TypedDict):
    symbol: str
    data: dict
    news: dict
    recommendation: str


def main():
    symbol = input("Enter Stock Symbol (e.g., AAPL, RELIANCE.NS): ").strip()

    # Define the LangGraph workflow
    workflow = StateGraph(StockState)

    # Add nodes
    workflow.add_node("fetch_data", d_a)
    workflow.add_node("fetch_news", n_a)
    workflow.add_node("analyze", r_a)

    # Define flow
    workflow.set_entry_point("fetch_data")
    workflow.add_edge("fetch_data", "fetch_news")
    workflow.add_edge("fetch_news", "analyze")
    workflow.add_edge("analyze", END)

    # Compile the graph
    app = workflow.compile()

    # Run the workflow manually
    print(f"\n🚀 Running stock analysis for {symbol}...\n")

    # Step 1: Fetch stock data
    stock_data = d_a(symbol)
    # Step 2: Fetch news
    news_data = n_a(symbol)
    # Step 3: Generate recommendation
    result = r_a(symbol, stock_data, news_data)

    # Display output
    print("\n📊 FINAL RECOMMENDATION:\n", result)


if __name__ == "__main__":
    main()
