"""
<Strategy title> — <one-line description>

Source: ALGOGENE community forum post #NNN by @author
License: MIT (https://github.com/algogene-fintech/strategy-lab)

Platform: ALGOGENE cloud backtest engine (https://algogene.com)
Paste this file into the Backtest editor, subscribe the instruments listed
in this folder's README, then Run.

Educational purposes only — not investment advice.
"""
from AlgoAPI import AlgoAPIUtil, AlgoAPI_Backtest


class AlgoEvent:
    def __init__(self):
        # ---- tunable parameters (keep all knobs here) ----
        self.param_example = 20
        # ---- state ----
        self.tradeID = {}   # symbol -> tradeID of open trade
        self.net_pos = {}   # symbol -> signed net volume
        self.evt = None
        self.universe = []

    # ---- lifecycle -------------------------------------------------------
    def start(self, mEvt):
        self.evt = AlgoAPI_Backtest.AlgoEvtHandler(self, mEvt)
        self.universe = mEvt["subscribeList"]
        self.evt.start()

    # ---- signals / helpers ----------------------------------------------
    def my_signal(self, symbol):
        """Return signal for symbol, or None if not enough history."""
        # res = self.evt.getHistoricalBar({"instrument": symbol}, n, "D")
        raise NotImplementedError

    def send_open(self, symbol, buysell, volume):
        o = AlgoAPIUtil.OrderObject()
        o.instrument = symbol
        o.openclose = "open"
        o.buysell = buysell          # 1 = buy, -1 = sell
        o.ordertype = 0              # 0 = market order
        o.volume = volume
        self.evt.sendOrder(o)

    def send_close(self, symbol):
        if symbol not in self.tradeID:
            return
        o = AlgoAPIUtil.OrderObject()
        o.tradeID = self.tradeID[symbol]
        o.openclose = "close"
        self.evt.sendOrder(o)

    # ---- engine callbacks ------------------------------------------------
    def on_bulkdatafeed(self, isSync, bd, ab):
        if not isSync:
            return
        nav = ab["NAV"]

    def on_orderfeed(self, of):
        if of.status == "success":
            if of.openclose == "open":
                self.tradeID[of.instrument] = of.tradeID
            elif of.openclose == "close":
                self.tradeID.pop(of.instrument, None)

    def on_openPositionfeed(self, op, oo, uo):
        # source of truth for open positions
        for symbol in op:
            self.net_pos[symbol] = op[symbol]["netVolume"]
        for symbol in list(self.net_pos.keys()):
            if symbol not in op:
                self.net_pos.pop(symbol)
