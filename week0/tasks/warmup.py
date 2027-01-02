"""
Week 0 warm-up 🔥  (do this before tasks.py)

Nine short functions to get your hands used to Python and NumPy.
Each one is only a few lines. Replace every `raise NotImplementedError` with your code.
Check your work any time with:   pytest week0 -k warmup

Stuck on syntax? Google it, there's no harm in googling. Every programmer does it daily. 🙂
"""

import numpy as np


# Part A
def total_cost(trades):
    return sum(price * qty for price, qty in trades)

def count_sides(orders):
    totals = {"buy": 0, "sell": 0}
    for order in orders:
        totals[order["side"]] += order["qty"]
    return totals

def best_quotes(bids, asks):
    best_bid = max(bids) if bids else None
    best_ask = min(asks) if asks else None
    return best_bid, best_ask

def clean_prices(raw):
    prices = []
    for item in raw:
        try:
            prices.append(float(item))
        except ValueError:
            pass
    return prices

# Part B
def returns(prices):
    return (prices[1:] - prices[:-1]) / prices[:-1]

def moving_average(prices, window):
    sums = np.cumsum(np.concatenate(([0], prices)))
    return (sums[window:] - sums[:-window]) / window

def big_moves(prices, threshold):
    return np.where(np.abs(np.diff(prices)) > threshold)[0] + 1

def normalize(x):
    return (x - np.mean(x)) / np.std(x)

def max_drawdown(pnl):
    return np.max(np.maximum.accumulate(pnl) - pnl)
