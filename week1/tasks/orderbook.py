"""
Week 1: your own order book 📒

Before you start, read learn/orderbook_guide.md. It explains what every function here is
responsible for, with small examples. This file only has the code.

Already written for you: Order, the book's data in __init__, and the helpers
_new_order, _record_trade, _book_side and _rest. Read them first, you'll use them.
You write everything marked  # TODO  (replace the `raise NotImplementedError` line).

Check your work any time with:   pytest week1 -k "not optional"
Watch your book work with:        python week1/tools/demo.py --step
"""

from collections import deque

import pandas as pd

TRADE_COLUMNS = ["price", "qty", "buyer", "seller", "buy_id", "sell_id", "aggressor", "time"]


class Order:
    """One order. Already written."""

    def __init__(self, id, trader, side, price, qty, time):
        self.id = id              # given by the book: 1, 2, 3, ...
        self.trader = trader      # a name like "Bea"
        self.side = side          # "buy" or "sell"
        self.price = price        # the limit price, or None for a market order
        self.qty = qty            # shares STILL UNFILLED: goes down as the order fills
        self.orig_qty = qty       # the size when it was sent
        self.time = time          # when it arrived, by the book's clock (earlier = smaller)

    def filled(self):
        """How many shares of this order have traded so far."""
        return self.orig_qty - self.qty

    def __repr__(self):   # what print(order) shows
        price = "market" if self.price is None else self.price
        return f"Order(#{self.id} {self.trader} {self.side} {self.qty}/{self.orig_qty} @ {price}, t={self.time})"


class OrderBook:
    """The matching engine. FIFOBook and ProRataBook inherit all of this and only change `allocate`."""

    def __init__(self):
        # Already written. This is everything the book knows:
        self.bids = {}     # price -> deque of resting buy Orders, earliest first
        self.asks = {}     # price -> deque of resting sell Orders, earliest first
        self.orders = {}   # id -> Order, for every order resting in the book
        self.trades = []   # list of trade dicts, oldest first
        self.clock = 0     # goes up by 1 for every new order

    # ---------------- helpers: already written ----------------

    def _new_order(self, trader, side, price, qty):
        """Check the inputs (ValueError if they're wrong), tick the clock, and make an Order."""
        if side not in ("buy", "sell"):
            raise ValueError(f"side must be 'buy' or 'sell', got {side!r}")
        if qty <= 0:
            raise ValueError(f"qty must be positive, got {qty}")
        if price is not None and price <= 0:
            raise ValueError(f"price must be positive, got {price}")
        self.clock += 1
        return Order(self.clock, trader, side, price, qty, self.clock)

    def _record_trade(self, incoming, resting, qty):
        """Add one trade to self.trades, at the RESTING order's price."""
        buy, sell = (incoming, resting) if incoming.side == "buy" else (resting, incoming)
        self.trades.append({
            "price": resting.price, "qty": qty,
            "buyer": buy.trader, "seller": sell.trader,
            "buy_id": buy.id, "sell_id": sell.id,
            "aggressor": incoming.side, "time": incoming.time,
        })

    def _book_side(self, side):
        """self.bids for "buy", self.asks for "sell"."""
        return self.bids if side == "buy" else self.asks

    def _rest(self, order):
        """Put an order at the BACK of the queue at its price, and remember it in self.orders."""
        levels = self._book_side(order.side)
        levels.setdefault(order.price, deque()).append(order)
        self.orders[order.id] = order

    # ---------------- 1. quotes ----------------

    def best_bid(self):
        return max(self.bids) if self.bids else None

    def best_ask(self):
        return min(self.asks) if self.asks else None

    def spread(self):
        if not self.bids or not self.asks:
            return None
        return self.best_ask() - self.best_bid()

    def mid(self):
        if not self.bids or not self.asks:
            return None
        return (self.best_bid() + self.best_ask()) / 2

    def depth(self, side, levels=5):
        book = self._book_side(side)
        prices = sorted(book, reverse=(side == "buy"))[:levels]
        return [(p, sum(o.qty for o in book[p]), len(book[p])) for p in prices]

    # ---------------- 2. matching ----------------

    def _crosses(self, order, level_price):
        if order.price is None:
            return True
        if order.side == "buy":
            return level_price <= order.price
        return level_price >= order.price

    def _match(self, order):
        other = self.asks if order.side == "buy" else self.bids
        while order.qty > 0 and other:
            price = min(other) if order.side == "buy" else max(other)
            if not self._crosses(order, price):
                break
            queue = other[price]
            take = min(order.qty, sum(o.qty for o in queue))
            for resting, shares in self.allocate(queue, take):
                self._record_trade(order, resting, shares)
                resting.qty -= shares
                order.qty -= shares
                if resting.qty == 0:
                    del self.orders[resting.id]
            left = deque(o for o in queue if o.qty > 0)
            if left:
                other[price] = left
            else:
                del other[price]

    def allocate(self, queue, qty):
        # Nothing to write here: FIFOBook and ProRataBook each have their own allocate.
        raise NotImplementedError("allocate is written in FIFOBook and ProRataBook")

    def add_limit(self, trader, side, price, qty, tif="GTC"):
        if tif != "GTC":   # keep this line until you try the optional IOC/FOK extra
            raise NotImplementedError("optional: IOC and FOK orders")
        if price is None:
            raise ValueError("a limit order needs a price")
        order = self._new_order(trader, side, price, qty)
        self._match(order)
        if order.qty > 0:
            self._rest(order)
        return order.id
        # TODO
        raise NotImplementedError("write add_limit")

    def add_market(self, trader, side, qty):
        order = self._new_order(trader, side, None, qty)
        self._match(order)
        return order.filled()

    # ---------------- 4. cancel and the trade log ----------------

    def cancel(self, order_id):
        order = self.orders.pop(order_id, None)
        if order is None:
            return False
        levels = self._book_side(order.side)
        levels[order.price].remove(order)
        if not levels[order.price]:
            del levels[order.price]
        return True

    def trades_df(self):
        return pd.DataFrame(self.trades, columns=TRADE_COLUMNS)

    # ---------------- optional ----------------

    def modify(self, order_id, new_price=None, new_qty=None):
        # OPTIONAL
        raise NotImplementedError("optional: modify")


class FIFOBook(OrderBook):
    """Price-time priority: at the same price, the earliest order fills first."""

    def allocate(self, queue, qty):
        fills = []
        for order in queue:
            if qty == 0:
                break
            shares = min(order.qty, qty)
            fills.append((order, shares))
            qty -= shares
        return fills


class ProRataBook(OrderBook):
    """Pro-rata: at the same price, fills are split in proportion to order size."""

    def allocate(self, queue, qty):
        total = sum(o.qty for o in queue)
        shares = [qty * o.qty // total for o in queue]
        left = qty - sum(shares)
        while left > 0:
            for i, order in enumerate(queue):
                if left > 0 and shares[i] < order.qty:
                    shares[i] += 1
                    left -= 1
        return [(o, n) for o, n in zip(queue, shares) if n > 0]


def call_auction(orders):
    # OPTIONAL
    raise NotImplementedError("optional: call_auction")
