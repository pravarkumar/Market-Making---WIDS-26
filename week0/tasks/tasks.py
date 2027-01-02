"""
Week 0 tasks ✍️

Do warmup.py first! Then fill in every function marked  # TODO. Replace the `raise NotImplementedError` line with your code.
Check your work any time with:   pytest week0
A failing test tells you what's wrong, so read its message. Stuck? Ask in the group!
"""

import numpy as np


# Task 1
def mid_price(bid, ask):
    return (bid + ask) / 2

def spread(bid, ask):
    return ask - bid

# Task 2
def random_walk(n_steps, start=100.0, step_size=1.0, seed=None):
    rng = np.random.default_rng(seed)
    steps = rng.choice([-step_size, step_size], size=n_steps)
    return start + np.concatenate(([0.0], np.cumsum(steps)))

# Task 3
def simulate_market_maker(prices, half_spread, trade_prob, seed=None):
    rng = np.random.default_rng(seed)
    n = len(prices)
    pnl = np.zeros(n)
    inventory = np.zeros(n, dtype=int)
    cash = 0.0
    held = 0

    for t in range(n):
        bid = prices[t] - half_spread
        ask = prices[t] + half_spread
        u = rng.random()

        if u < trade_prob:          # you buy at bid
            held += 1
            cash -= bid
        elif u < 2 * trade_prob:    # you sell at ask
            held -= 1
            cash += ask

        inventory[t] = held
        pnl[t] = cash + held * prices[t]

    return pnl, inventory

