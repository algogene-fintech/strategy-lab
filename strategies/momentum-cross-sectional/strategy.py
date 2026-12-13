"""
Cross-sectional momentum (long-short, monthly rebalance) — beginner tutorial.

Source: ALGOGENE community forum post #483 by Hiroki
https://algogene.com/community/post/483
Ported to algogene-fintech/strategy-lab with author credit. MIT license.

Platform: ALGOGENE cloud backtest engine (https://algogene.com)
Setup: subscribe a basket of liquid equities (see this folder's README),
daily bars, then paste-and-run.

Educational purposes only — not investment advice.
"""
from AlgoAPI import AlgoAPIUtil, AlgoAPI_Backtest
import math


class AlgoEvent:
    def __init__(self):
        self.long_n = 3            # long top 3 by 30d momentum
        self.short_n = 3           # short bottom 3 by 30d momentum
        self.mom_days = 30         # lookback: sum of past 30 daily returns
        self.stoploss = 0.10       # close position on 10% adverse move
        self.rebalance_day = 2     # rebalance on 2nd trading day of each month
        self.cur_month = None
        self.last_date = None
        self.day_count = 0
        self.tradeID = {}          # symbol -> tradeID of the open trade
        self.net_pos = {}          # symbol -> signed net volume
        self.openinfo = {}         # symbol -> entry side and price

    def start(self, mEvt):
        self.evt = AlgoAPI_Backtest.AlgoEvtHandler(self, mEvt)
        self.universe = mEvt['subscribeList']
        self.evt.start()

    def momentum(self, symbol):
        res = self.evt.getHistoricalBar({"instrument": symbol}, self.mom_days + 1, 'D')
        if len(res) < self.mom_days + 1:
            return None
        closes = [res[t]['c'] for t in res]
        total = 0.0
        for i in range(1, len(closes)):
            total += closes[i] / closes[i - 1] - 1.0
        return total

    def send_close(self, symbol):
        if symbol not in self.tradeID:
            return
        order = AlgoAPIUtil.OrderObject()
        order.tradeID = self.tradeID[symbol]
        order.openclose = 'close'
        self.evt.sendOrder(order)

    def send_open(self, symbol, buysell, volume):
        order = AlgoAPIUtil.OrderObject()
        order.instrument = symbol
        order.openclose = 'open'
        order.buysell = buysell
        order.ordertype = 0
        order.volume = volume
        self.evt.sendOrder(order)

    def on_bulkdatafeed(self, isSync, bd, ab):
        if not isSync:
            return
        if self.universe[0] not in bd:
            return
        ts = bd[self.universe[0]]['timestamp']
        d = ts.date()

        if self.cur_month != (d.year, d.month):
            self.cur_month = (d.year, d.month)
            self.day_count = 0
        if d != self.last_date:
            self.last_date = d
            self.day_count += 1

        # stop-loss on open positions (from fill price, checked every bar)
        for symbol in list(self.openinfo.keys()):
            if symbol not in bd or symbol not in self.tradeID:
                continue
            price = bd[symbol]['lastPrice']
            info = self.openinfo[symbol]
            if info['buysell'] == 1 and price <= info['openprice'] * (1 - self.stoploss):
                self.send_close(symbol)
            elif info['buysell'] == -1 and price >= info['openprice'] * (1 + self.stoploss):
                self.send_close(symbol)

        # rank + rebalance on the Nth trading day of the month
        if self.day_count != self.rebalance_day:
            return

        mom = {}
        for symbol in self.universe:
            m = self.momentum(symbol)
            if m is not None:
                mom[symbol] = m
        if len(mom) < self.long_n + self.short_n:
            return
        ranked = sorted(mom.keys(), key=lambda s: mom[s], reverse=True)
        longs = ranked[:self.long_n]
        shorts = ranked[-self.short_n:]

        targets = {}
        for s in longs:
            targets[s] = 1
        for s in shorts:
            targets[s] = -1

        nav = ab['NAV']
        leg_notional = nav / (self.long_n + self.short_n)

        # close names that dropped out of both baskets or flipped sides
        for symbol in list(self.net_pos.keys()):
            cur = self.net_pos[symbol]
            want = targets.get(symbol, 0)
            if cur != 0 and (want == 0 or want * cur < 0):
                self.send_close(symbol)

        # open names we want but do not yet hold (same-side holds are kept)
        for symbol, side in targets.items():
            if self.net_pos.get(symbol, 0) != 0:
                continue
            if symbol not in bd:
                continue
            price = bd[symbol]['lastPrice']
            volume = math.floor(leg_notional / price * 10000) / 10000.0
            if volume < 0.0001:
                continue
            self.send_open(symbol, side, volume)

    def on_orderfeed(self, of):
        if of.status == 'success':
            if of.openclose == 'open':
                self.tradeID[of.instrument] = of.tradeID
            elif of.openclose == 'close':
                self.tradeID.pop(of.instrument, None)

    def on_openPositionfeed(self, op, oo, uo):
        for symbol in op:
            self.net_pos[symbol] = op[symbol]['netVolume']
        for symbol in list(self.net_pos.keys()):
            if symbol not in op:
                self.net_pos.pop(symbol)
        for tid in oo:
            rec = oo[tid]
            if rec['instrument'] in self.universe:
                self.openinfo[rec['instrument']] = {
                    'buysell': rec['buysell'],
                    'openprice': rec['openprice']}
        for symbol in list(self.openinfo.keys()):
            if symbol not in op:
                self.openinfo.pop(symbol)
