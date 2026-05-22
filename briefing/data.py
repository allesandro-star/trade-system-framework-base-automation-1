"""Sample/mock briefing inputs.

Every value below is SAMPLE DATA modelled on the structure of the War Room
"Data Briefing Log" Notion database. It exists so the briefing can run without
live network access. To go live, replace `load_raw_briefing()` with a feed
from the scrapers (Binance, FRED, Coinglass, alternative.me, ...).
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CryptoMetrics:
    btc_price: float
    btc_change_7d: float          # percent
    btc_dominance: float          # percent
    eth_dominance: float          # percent
    regime_200dma: str            # BULL / BEAR / TRANSITION
    rsi_weekly: float
    atr_weekly: float             # USD
    atr_weekly_pct: float         # percent
    ma20_weekly: float
    ma50_weekly: float
    ma200_weekly: float
    funding_rate: float           # percent, Binance Futures
    open_interest_usd: float
    fear_greed: int
    fear_greed_label: str


@dataclass
class OnChainMetrics:
    mvrv_zscore: float
    nupl: float
    nupl_label: str
    lth_supply_btc: float                 # long-term holder supply
    exchange_netflow_btc: float           # negative = outflow (bullish)
    etf_flows_weekly_usd: float           # negative = net outflow
    stablecoin_supply_usd: float
    stablecoin_change_7d: float           # percent


@dataclass
class MacroMetrics:
    fed_rate: float                       # percent
    m2_us_usd: float
    m2_change_6m: float                   # percent
    dxy: float
    yield_2y: float                       # percent
    yield_10y: float                      # percent
    yield_2s10s_bp: float                 # basis points
    vix: float
    fed_balance_sheet_usd: float
    tga_usd: float
    rrp_usd: float
    hyg_lqd_ratio: float


@dataclass
class Position:
    symbol: str
    side: str                             # Long / Short
    avg_entry: float
    quantity: float
    current_price: float
    stop_loss: float
    target: float
    entry_date: str
    note: str = ""


@dataclass
class Session:
    code: str
    title: str
    date: str
    conviction: int
    stance: str
    summary: str


@dataclass
class Prediction:
    source: str
    description: str
    kind: str                             # Target / Stop / Conditional
    trigger_level: float
    current_value: float
    hit_when: str                         # "above" or "below" trigger_level
    settle_note: str = ""


@dataclass
class RawBriefing:
    briefing_date: str
    crypto: CryptoMetrics
    onchain: OnChainMetrics
    macro: MacroMetrics
    positions: list = field(default_factory=list)
    sessions: list = field(default_factory=list)
    predictions: list = field(default_factory=list)


def load_raw_briefing() -> RawBriefing:
    """Return the sample briefing inputs for 2026-05-22.

    Figures are a plausible evolution of the real 2026-05-20 Data Briefing
    entry in Notion, kept internally consistent for demonstration.
    """
    crypto = CryptoMetrics(
        btc_price=79_450.0,
        btc_change_7d=-1.8,
        btc_dominance=58.0,
        eth_dominance=9.8,
        regime_200dma="BULL",
        rsi_weekly=62.4,
        atr_weekly=5_810.0,
        atr_weekly_pct=7.3,
        ma20_weekly=75_800.0,
        ma50_weekly=94_046.0,
        ma200_weekly=61_900.0,
        funding_rate=0.0102,
        open_interest_usd=8_210_000_000.0,
        fear_greed=32,
        fear_greed_label="Fear",
    )

    onchain = OnChainMetrics(
        mvrv_zscore=0.81,
        nupl=0.31,
        nupl_label="Optimism",
        lth_supply_btc=16_270_000.0,
        exchange_netflow_btc=-1_240.0,
        etf_flows_weekly_usd=-0.74e9,
        stablecoin_supply_usd=267.3e9,
        stablecoin_change_7d=0.30,
    )

    macro = MacroMetrics(
        fed_rate=3.63,
        m2_us_usd=22.74e12,
        m2_change_6m=2.3,
        dxy=98.85,
        yield_2y=4.04,
        yield_10y=4.61,
        yield_2s10s_bp=57.0,
        vix=16.9,
        fed_balance_sheet_usd=6.73e12,
        tga_usd=812e9,
        rrp_usd=13e9,
        hyg_lqd_ratio=0.745,
    )

    positions = [
        Position(
            symbol="BTC",
            side="Long",
            avg_entry=74_200.0,
            quantity=0.18,
            current_price=79_450.0,
            stop_loss=71_500.0,
            target=92_000.0,
            entry_date="2026-05-11",
            note="Core spot accumulation, scaled in through the $77k drop.",
        ),
        Position(
            symbol="TRX",
            side="Long",
            avg_entry=0.331,
            quantity=38_000.0,
            current_price=0.3612,
            stop_loss=0.298,
            target=0.420,
            entry_date="2026-04-28",
            note="Held through Sesi #004 override (antifragility / utility thesis).",
        ),
    ]

    sessions = [
        Session(
            code="Sesi #008",
            title="ETF Watch Week 3/4 + LTH Acceleration Through Drop",
            date="2026-05-20",
            conviction=64,
            stance="Small accumulation (56-70 bucket)",
            summary="ETF outflows slowing; long-term holders kept absorbing "
                    "supply through the drop to $77k. Majority leaned cautious-bullish.",
        ),
        Session(
            code="Sesi #007",
            title="DXY Roll-Over vs Sticky Funding",
            date="2026-05-16",
            conviction=58,
            stance="Observation (41-55 bucket edge)",
            summary="Dollar weakness constructive but perp funding stayed "
                    "elevated; the room waited for confirmation rather than adding.",
        ),
        Session(
            code="Sesi #006",
            title="Is $75k the Cycle Re-Test?",
            date="2026-05-13",
            conviction=71,
            stance="Medium position (71-85 bucket)",
            summary="Weekly MA20 held as support; Wyckoff read a spring off the "
                    "$75k area. Highest-conviction call of the recent run.",
        ),
    ]

    predictions = [
        Prediction(
            source="Sesi #008",
            description="BTC reclaims $80,000 within the week",
            kind="Conditional",
            trigger_level=80_000.0,
            current_value=crypto.btc_price,
            hit_when="above",
        ),
        Prediction(
            source="Position: BTC Long",
            description="BTC protective stop at $71,500",
            kind="Stop",
            trigger_level=71_500.0,
            current_value=crypto.btc_price,
            hit_when="below",
        ),
        Prediction(
            source="Position: BTC Long",
            description="BTC swing target at $92,000",
            kind="Target",
            trigger_level=92_000.0,
            current_value=crypto.btc_price,
            hit_when="above",
        ),
        Prediction(
            source="Sesi #004 override",
            description="TRX hold thesis (antifragility / utility)",
            kind="Conditional",
            trigger_level=0.298,
            current_value=0.3612,
            hit_when="below",
            settle_note="Override outcome settles 2026-06-13.",
        ),
    ]

    return RawBriefing(
        briefing_date="2026-05-22",
        crypto=crypto,
        onchain=onchain,
        macro=macro,
        positions=positions,
        sessions=sessions,
        predictions=predictions,
    )
