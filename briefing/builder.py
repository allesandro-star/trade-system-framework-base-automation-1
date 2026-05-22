"""The `/briefing` procedure.

Takes the raw briefing inputs and derives the views the War Room needs before
a session: position PnL, a portfolio roll-up, the status of every active
prediction, and a bullish/bearish signal tally.
"""

from __future__ import annotations

from dataclasses import dataclass

from .data import RawBriefing, load_raw_briefing


@dataclass
class PositionPnL:
    symbol: str
    side: str
    avg_entry: float
    quantity: float
    current_price: float
    notional_entry: float
    current_value: float
    unrealized_usd: float
    unrealized_pct: float
    stop_loss: float
    target: float
    dist_to_stop_pct: float
    dist_to_target_pct: float
    entry_date: str
    note: str


@dataclass
class PortfolioSummary:
    notional_entry: float
    current_value: float
    unrealized_usd: float
    unrealized_pct: float
    open_positions: int
    winners: int
    losers: int


@dataclass
class PredictionStatus:
    source: str
    description: str
    kind: str
    trigger_level: float
    current_value: float
    status: str            # HIT / PENDING / SAFE
    distance_pct: float
    settle_note: str


@dataclass
class Signal:
    label: str
    reading: str
    assessment: str        # bullish / bearish / neutral


@dataclass
class Briefing:
    briefing_date: str
    regime: str
    status: str
    crypto: object
    onchain: object
    macro: object
    positions: list
    portfolio: PortfolioSummary
    sessions: list
    predictions: list
    signals: list
    watchlist: list
    bias: str
    bull_count: int
    bear_count: int
    neutral_count: int


def _position_pnl(pos) -> PositionPnL:
    notional = pos.avg_entry * pos.quantity
    value = pos.current_price * pos.quantity
    if pos.side == "Long":
        unrealized = value - notional
    else:
        unrealized = notional - value
    unrealized_pct = (unrealized / notional * 100) if notional else 0.0
    dist_stop = (pos.current_price - pos.stop_loss) / pos.current_price * 100
    dist_target = (pos.target - pos.current_price) / pos.current_price * 100
    return PositionPnL(
        symbol=pos.symbol,
        side=pos.side,
        avg_entry=pos.avg_entry,
        quantity=pos.quantity,
        current_price=pos.current_price,
        notional_entry=notional,
        current_value=value,
        unrealized_usd=unrealized,
        unrealized_pct=unrealized_pct,
        stop_loss=pos.stop_loss,
        target=pos.target,
        dist_to_stop_pct=dist_stop,
        dist_to_target_pct=dist_target,
        entry_date=pos.entry_date,
        note=pos.note,
    )


def _portfolio(positions) -> PortfolioSummary:
    notional = sum(p.notional_entry for p in positions)
    value = sum(p.current_value for p in positions)
    unrealized = sum(p.unrealized_usd for p in positions)
    pct = (unrealized / notional * 100) if notional else 0.0
    return PortfolioSummary(
        notional_entry=notional,
        current_value=value,
        unrealized_usd=unrealized,
        unrealized_pct=pct,
        open_positions=len(positions),
        winners=sum(1 for p in positions if p.unrealized_usd > 0),
        losers=sum(1 for p in positions if p.unrealized_usd < 0),
    )


def _prediction_status(pred) -> PredictionStatus:
    if pred.hit_when == "above":
        hit = pred.current_value >= pred.trigger_level
    else:
        hit = pred.current_value <= pred.trigger_level

    distance = abs(pred.current_value - pred.trigger_level) / pred.trigger_level * 100

    if hit:
        status = "HIT"
    elif pred.kind == "Stop":
        status = "SAFE"
    else:
        status = "PENDING"

    return PredictionStatus(
        source=pred.source,
        description=pred.description,
        kind=pred.kind,
        trigger_level=pred.trigger_level,
        current_value=pred.current_value,
        status=status,
        distance_pct=distance,
        settle_note=pred.settle_note,
    )


def _signals(crypto, onchain, macro) -> list:
    signals = []

    signals.append(Signal(
        "200DMA regime",
        f"{crypto.regime_200dma} (price ${crypto.btc_price:,.0f} vs "
        f"MA200 ${crypto.ma200_weekly:,.0f})",
        "bullish" if crypto.regime_200dma == "BULL" else
        "bearish" if crypto.regime_200dma == "BEAR" else "neutral",
    ))

    if crypto.btc_price > crypto.ma50_weekly:
        trend = "bullish"
    elif crypto.btc_price > crypto.ma20_weekly:
        trend = "neutral"
    else:
        trend = "bearish"
    signals.append(Signal(
        "Weekly trend structure",
        f"Price vs MA20 ${crypto.ma20_weekly:,.0f} / MA50 ${crypto.ma50_weekly:,.0f}",
        trend,
    ))

    if crypto.funding_rate < 0:
        fund = "bullish"
        fund_txt = "negative funding, shorts paying"
    elif crypto.funding_rate < 0.03:
        fund = "neutral"
        fund_txt = "mildly positive, not overheated"
    else:
        fund = "bearish"
        fund_txt = "elevated, crowded longs"
    signals.append(Signal(
        "Perp funding rate",
        f"{crypto.funding_rate:+.4f}% ({fund_txt})",
        fund,
    ))

    if crypto.fear_greed <= 35:
        fg = "bullish"
        fg_txt = "contrarian buy zone"
    elif crypto.fear_greed >= 70:
        fg = "bearish"
        fg_txt = "contrarian caution"
    else:
        fg = "neutral"
        fg_txt = "balanced sentiment"
    signals.append(Signal(
        "Fear & Greed",
        f"{crypto.fear_greed} ({crypto.fear_greed_label}) - {fg_txt}",
        fg,
    ))

    signals.append(Signal(
        "Exchange netflow",
        f"{onchain.exchange_netflow_btc:+,.0f} BTC "
        f"({'outflow - accumulation' if onchain.exchange_netflow_btc < 0 else 'inflow - distribution'})",
        "bullish" if onchain.exchange_netflow_btc < 0 else "bearish",
    ))

    etf_b = onchain.etf_flows_weekly_usd / 1e9
    signals.append(Signal(
        "Spot ETF flows (weekly)",
        f"${etf_b:+.2f}B net",
        "bullish" if etf_b > 0 else "bearish",
    ))

    if onchain.mvrv_zscore < 1:
        mvrv = "bullish"
        mvrv_txt = "deep value zone, room to run"
    elif onchain.mvrv_zscore > 5:
        mvrv = "bearish"
        mvrv_txt = "cycle-top risk zone"
    else:
        mvrv = "neutral"
        mvrv_txt = "mid-cycle"
    signals.append(Signal(
        "MVRV Z-Score",
        f"{onchain.mvrv_zscore:.2f} ({mvrv_txt})",
        mvrv,
    ))

    if macro.dxy < 100:
        dxy = "bullish"
        dxy_txt = "dollar soft, liquidity tailwind"
    elif macro.dxy > 106:
        dxy = "bearish"
        dxy_txt = "dollar strong, liquidity headwind"
    else:
        dxy = "neutral"
        dxy_txt = "dollar range-bound"
    signals.append(Signal(
        "US Dollar Index",
        f"{macro.dxy:.2f} ({dxy_txt})",
        dxy,
    ))

    return signals


def _watchlist(positions, predictions, sessions) -> list:
    """Concrete action items for the next War Room session."""
    items = []

    for pr in predictions:
        if pr.status == "PENDING" and pr.kind in ("Conditional", "Target"):
            items.append(
                f"Track '{pr.description}' - {pr.distance_pct:.1f}% from "
                f"trigger (source: {pr.source})."
            )

    for pos in positions:
        if pos.unrealized_usd < 0:
            items.append(
                f"{pos.symbol} {pos.side} is underwater at "
                f"{pos.unrealized_pct:+.1f}% - reassess thesis vs the "
                f"{pos.dist_to_stop_pct:.1f}% stop buffer."
            )
        else:
            items.append(
                f"{pos.symbol} {pos.side} stop sits {pos.dist_to_stop_pct:.1f}% "
                f"below spot; {pos.unrealized_pct:+.1f}% unrealized cushion in hand."
            )

    if sessions:
        top = max(sessions, key=lambda s: s.conviction)
        items.append(
            f"Re-test the highest-conviction recent call - {top.code} "
            f"(conviction {top.conviction}) - against today's data."
        )

    items.append(
        "Run /sesi-retro for any session >= 14 days old to keep the "
        "calibration loop closed."
    )
    return items


def run_briefing(raw: RawBriefing | None = None) -> Briefing:
    """Run the `/briefing` procedure and return a fully derived Briefing."""
    if raw is None:
        raw = load_raw_briefing()

    positions = [_position_pnl(p) for p in raw.positions]
    portfolio = _portfolio(positions)
    predictions = [_prediction_status(p) for p in raw.predictions]
    signals = _signals(raw.crypto, raw.onchain, raw.macro)

    bull = sum(1 for s in signals if s.assessment == "bullish")
    bear = sum(1 for s in signals if s.assessment == "bearish")
    neutral = sum(1 for s in signals if s.assessment == "neutral")

    if bull - bear >= 3:
        bias = "RISK-ON"
    elif bull - bear >= 1:
        bias = "CAUTIOUS RISK-ON"
    elif bear - bull >= 3:
        bias = "RISK-OFF"
    elif bear - bull >= 1:
        bias = "CAUTIOUS RISK-OFF"
    else:
        bias = "NEUTRAL"

    status = "Ready" if portfolio.open_positions and signals else "Incomplete"
    watchlist = _watchlist(positions, predictions, raw.sessions)

    return Briefing(
        briefing_date=raw.briefing_date,
        regime=raw.crypto.regime_200dma,
        status=status,
        crypto=raw.crypto,
        onchain=raw.onchain,
        macro=raw.macro,
        positions=positions,
        portfolio=portfolio,
        sessions=raw.sessions,
        predictions=predictions,
        signals=signals,
        watchlist=watchlist,
        bias=bias,
        bull_count=bull,
        bear_count=bear,
        neutral_count=neutral,
    )
