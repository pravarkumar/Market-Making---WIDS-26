"""
Week 1 experiment: same orders, two rules. Who wins? 🥊

Fill in the two functions, then run   python week1/tasks/experiment.py
and answer the questions in answers.txt.
Check your work with   pytest week1 -k experiment
What each function should do is in learn/orderbook_guide.md (section 7).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))  # finds the helpers in week1/tools

from orderbook import FIFOBook, ProRataBook
from orders_data import FIFO_VS_PRORATA, HARRIS_ORDERS, submit

def fills_by_trader(df):
    """Shares traded by each trader, buying or selling, as a dict."""
    if df.empty:
        return {}
    bought = df.groupby("buyer")["qty"].sum()
    sold = df.groupby("seller")["qty"].sum()
    total = bought.add(sold, fill_value=0)
    return {trader: int(qty) for trader, qty in total.items()}


def run_both(orders):
    """The same orders through a fresh FIFOBook and a fresh ProRataBook: (fifo_fills, prorata_fills)."""
    results = []
    for book in (FIFOBook(), ProRataBook()):
        for order in orders:
            submit(book, order)
        results.append(fills_by_trader(book.trades_df()))
    return results[0], results[1]

if __name__ == "__main__":
    for name, orders in [("FIFO vs pro-rata example", FIFO_VS_PRORATA), ("Harris's nine orders", HARRIS_ORDERS)]:
        fifo, prorata = run_both(orders)
        print(f"\n{name}")
        print(f"  {'trader':<8}{'FIFO':>6}{'pro-rata':>10}")
        for trader in sorted(fifo.keys() | prorata.keys()):
            print(f"  {trader:<8}{fifo.get(trader, 0):>6}{prorata.get(trader, 0):>10}")
