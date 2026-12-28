"""
Psychological Line (PSY) sentiment strategy for BTCUSD — long-only mean reversion.

Source: ALGOGENE community forum post #477 by TingTing
https://algogene.com/community/post/477
Ported to algogene-fintech/strategy-lab with author credit. MIT license.

Platform: ALGOGENE cloud backtest engine (https://algogene.com)
Setup: instrument BTCUSD, daily bars, long-only (no short selling), then paste-and-run.
Rules: buy when PSY(12) crosses DOWN through 30 (crowd too pessimistic),
close the long when PSY crosses UP through 70 (crowd too euphoric).

Educational purposes only — not investment advice.
"""
from AlgoAPI import AlgoAPIUtil, AlgoAPI_Backtest


class AlgoEvent:
    def __init__(self):
        # ---- strategy parameters ----
        self.myinstrument = 'BTCUSD'
        self.timeperiod = 12           # PSY lookback (daily bars)
        self.num_bar = 14              # bars requested (>= timeperiod+1)
        self.psy_buy = 30              # buy when PSY crosses DOWN through this
        self.psy_sell = 70             # close when PSY crosses UP through this
        self.volume = 0.01             # fixed size (replaces 1/n of the stock version)
        self.max_hold_days = 20        # 0 = disabled; else platform auto-close after N days
        self.sl_distance = None        # optional absolute-price stop, e.g. 2000.0
        self.tp_distance = None        # optional absolute-price target

        # ---- internal state ----
        self.last_tradeTime = None     # debounce: evaluate once per daily bar
        self.trade_id = None
        self.net_pos = 0               # +1 long / 0 flat

    def start(self, mEvt):
        self.evt = AlgoAPI_Backtest.AlgoEvtHandler(self, mEvt)
        self.evt.start()

    # ---------------- helpers ----------------
    def PSY_cal(self, prices, timeperiod=12):
        """Psychological line: % of up-days within the last `timeperiod` bars."""
        PSY = [None] * len(prices)
        if len(prices) <= timeperiod:
            return PSY
        for i in range(timeperiod, len(prices)):
            up = 0
            for j in range(timeperiod):
                if prices[i - j] > prices[i - j - 1]:
                    up += 1
            PSY[i] = 100.0 * up / timeperiod
        return PSY

    def open_position(self, buysell, price):
        order = AlgoAPIUtil.OrderObject()
        order.instrument = self.myinstrument
        order.openclose = 'open'
        order.buysell = buysell                    # 1 buy / -1 sell
        order.ordertype = 0                        # market
        order.volume = self.volume
        if self.max_hold_days > 0:                 # max holding period (seconds)
            order.holdtime = self.max_hold_days * 24 * 3600
        if self.sl_distance is not None:
            order.stopLossLevel = price - self.sl_distance if buysell == 1 else price + self.sl_distance
        if self.tp_distance is not None:
            order.takeProfitLevel = price + self.tp_distance if buysell == 1 else price - self.tp_distance
        self.evt.sendOrder(order)

    def close_position(self):
        if self.trade_id is None:
            return
        order = AlgoAPIUtil.OrderObject()
        order.tradeID = self.trade_id
        order.openclose = 'close'
        self.evt.sendOrder(order)
        self.trade_id = None

    # ---------------- callbacks ----------------
    def on_bulkdatafeed(self, isSync, bd, ab):
        if self.myinstrument not in bd:
            return
        if ab and ab.get('NAV', 0) <= 0:
            return

        ts = bd[self.myinstrument]['timestamp']
        if self.last_tradeTime == ts:              # once per daily bar
            return
        self.last_tradeTime = ts

        contract = {"instrument": self.myinstrument}
        res = self.evt.getHistoricalBar(contract, self.num_bar, 'D')
        if len(res) < self.num_bar:                # warm-up guard
            return
        closes = [res[t]['c'] for t in res]

        PSY = self.PSY_cal(closes, self.timeperiod)
        if PSY[-1] is None or PSY[-2] is None:
            return

        price = bd[self.myinstrument]['lastPrice']
        buy_signal = PSY[-2] > self.psy_buy and PSY[-1] < self.psy_buy      # cross down through psy_buy (30)
        sell_signal = PSY[-2] < self.psy_sell and PSY[-1] > self.psy_sell   # cross up through psy_sell (70)

        if self.net_pos == 0 and buy_signal:
            self.open_position(1, price)
        elif self.net_pos > 0 and sell_signal:
            self.close_position()

    def on_orderfeed(self, of):
        if of.status == 'success' and of.openclose == 'open':
            self.trade_id = of.tradeID
            self.evt.consoleLog('open fill', of.instrument, of.fill_price, of.fill_volume)
        elif of.status in ('reject', 'kill'):
            self.evt.consoleLog('order failed', of.status, of.instrument)
            self.trade_id = None

    def on_openPositionfeed(self, op, oo, uo):
        if self.myinstrument in op:
            netv = op[self.myinstrument]['netVolume']
            self.net_pos = 1 if netv > 0 else (-1 if netv < 0 else 0)
        else:
            self.net_pos = 0
            self.trade_id = None

    def on_dailyPLfeed(self, pl):
        pass
