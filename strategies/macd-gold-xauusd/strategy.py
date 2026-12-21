"""
MACD trend-following for gold (XAUUSD) — histogram zero-cross, long/short.

Source: ALGOGENE community forum post #478 by Henry Tsai
https://algogene.com/community/post/478
Ported to algogene-fintech/strategy-lab with author credit. MIT license.

Platform: ALGOGENE cloud backtest engine (https://algogene.com)
Setup: instrument XAUUSD, daily bars, short selling ENABLED, then paste-and-run.
Rules: go long on MACD histogram zero-cross up (golden cross), flip short on
zero-cross down (death cross); ~98% of available balance per position, market orders.

Educational purposes only — not investment advice.
"""
from AlgoAPI import AlgoAPIUtil, AlgoAPI_Backtest


class AlgoEvent:
    def __init__(self):
        self.instrument = 'XAUUSD'
        # MACD parameters (same as original strategy: 12, 26, 9)
        self.fast = 12
        self.slow = 26
        self.signal = 9
        self.allow_short = True      # death cross -> SHORT (short selling enabled in settings)
        self.capital_frac = 0.98     # "full position" sizing, small buffer for costs
        # state
        self.last_bar_time = None
        self.pos_state = 0           # 1 long, -1 short, 0 flat
        self.desired = 0
        self.open_orders = {}        # tradeID -> filled open positions

    def start(self, mEvt):
        self.evt = AlgoAPI_Backtest.AlgoEvtHandler(self, mEvt)
        self.contractSize = self.evt.getContractSpec(self.instrument)["contractSize"]
        self.evt.start()

    # ---------- indicator ----------
    def ema_series(self, values, period):
        # EMA seeded with SMA (talib convention)
        if len(values) < period:
            return None
        k = 2.0 / (period + 1)
        prev = sum(values[:period]) / period
        out = [prev]
        for v in values[period:]:
            prev = v * k + prev * (1 - k)
            out.append(prev)
        return out

    def macd_hist(self, closes):
        ema_f = self.ema_series(closes, self.fast)
        ema_s = self.ema_series(closes, self.slow)
        if ema_f is None or ema_s is None:
            return None
        n = min(len(ema_f), len(ema_s))
        dif = [ema_f[-n + i] - ema_s[-n + i] for i in range(n)]
        dea = self.ema_series(dif, self.signal)
        if dea is None:
            return None
        m = min(len(dif), len(dea))
        return [dif[-m + i] - dea[-m + i] for i in range(m)]

    # ---------- order helpers ----------
    def close_all_btc(self):
        for tradeID in list(self.open_orders.keys()):
            if self.open_orders[tradeID]['instrument'] == self.instrument:
                order = AlgoAPIUtil.OrderObject()
                order.tradeID = tradeID
                order.openclose = 'close'
                self.evt.sendOrder(order)

    def open_full_position(self, buysell, price, ab):
        volume = round(ab['availableBalance'] * self.capital_frac / price / self.contractSize, 4)
        if volume <= 0:
            self.evt.consoleLog('skip open: insufficient balance')
            return
        order = AlgoAPIUtil.OrderObject()
        order.instrument = self.instrument
        order.openclose = 'open'
        order.buysell = buysell
        order.ordertype = 0
        order.volume = volume
        order.orderRef = 'macd_%s' % ('L' if buysell == 1 else 'S')
        self.evt.sendOrder(order)

    # ---------- main logic: daily bars ----------
    def on_bulkdatafeed(self, isSync, bd, ab):
        if self.instrument not in bd:
            return
        ts = bd[self.instrument]['timestamp']
        if ts == self.last_bar_time:
            return
        self.last_bar_time = ts

        res = self.evt.getHistoricalBar({"instrument": self.instrument}, 200, 'D')
        if len(res) < self.slow + self.signal + 5:
            return
        closes = [res[t]['c'] for t in res]
        hist = self.macd_hist(closes)
        if hist is None or len(hist) < 2:
            return
        h_now, h_prev = hist[-1], hist[-2]
        price = bd[self.instrument]['lastPrice']

        # signal detection (MACD histogram zero-cross)
        if h_now > 0 and h_prev <= 0:
            self.desired = 1
            self.evt.consoleLog('MACD golden cross @ %s hist=%.4f' % (ts, h_now))
        elif h_now < 0 and h_prev >= 0:
            self.desired = -1 if self.allow_short else 0
            self.evt.consoleLog('MACD death cross @ %s hist=%.4f' % (ts, h_now))

        # act to reach desired state (also retries after a rejected open)
        if self.desired != 0 and self.pos_state != self.desired:
            self.close_all_btc()
            self.open_full_position(self.desired, price, ab)
            self.pos_state = self.desired

    def on_orderfeed(self, of):
        if of.status == 'success':
            if of.openclose == 'open':
                self.evt.consoleLog('open filled', of.tradeID, of.instrument, of.buysell,
                                    of.fill_volume, of.fill_price)
            else:
                self.evt.consoleLog('close filled', of.tradeID, of.instrument, of.fill_price)
        elif of.status == 'reject':
            if of.openclose == 'open':
                self.pos_state = 0   # allow retry on next bar
            self.evt.consoleLog('order rejected', of.tradeID, of.instrument, of.openclose)

    def on_openPositionfeed(self, op, oo, uo):
        self.open_orders = dict(oo)

    # ---------- unused callbacks ----------
    def on_marketdatafeed(self, md, ab):
        pass

    def on_newsdatafeed(self, nd):
        pass

    def on_weatherdatafeed(self, wd):
        pass

    def on_econsdatafeed(self, ed):
        pass

    def on_corpAnnouncement(self, ca):
        pass

    def on_dailyPLfeed(self, pl):
        pass
