"""Fetch and normalize market data from public sources."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import yfinance as yf

from services.fpi_country_flows import build_country_flow_payload
from services.nse_client import fetch_market_breadth, fetch_option_chain_summary
from services.prediction import PredictionResult, compute_prediction


def _pct_change(current: float | None, previous: float | None) -> float | None:
    if current is None or previous is None or previous == 0:
        return None
    return ((current - previous) / previous) * 100


def _safe_last(ticker: yf.Ticker) -> tuple[float | None, float | None]:
    try:
        hist = ticker.history(period="5d", interval="1d")
        if hist.empty:
            return None, None
        close = float(hist["Close"].iloc[-1])
        prev = float(hist["Close"].iloc[-2]) if len(hist) > 1 else close
        return close, prev
    except Exception:
        return None, None


def _prev_day_range(ticker: yf.Ticker) -> tuple[float | None, float | None, float | None]:
    try:
        hist = ticker.history(period="10d", interval="1d")
        if len(hist) < 2:
            return None, None, None
        prev = hist.iloc[-2]
        return float(prev["High"]), float(prev["Low"]), float(prev["Close"])
    except Exception:
        return None, None, None


def _intraday_points(ticker: yf.Ticker, period: str = "5d") -> list[dict[str, Any]]:
    try:
        hist = ticker.history(period=period, interval="15m")
        if hist.empty:
            hist = ticker.history(period=period, interval="1h")
        points = []
        for idx, row in hist.iterrows():
            ts = idx.to_pydatetime()
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            points.append(
                {
                    "time": ts.isoformat(),
                    "open": round(float(row["Open"]), 2),
                    "high": round(float(row["High"]), 2),
                    "low": round(float(row["Low"]), 2),
                    "close": round(float(row["Close"]), 2),
                    "volume": int(row.get("Volume", 0) or 0),
                }
            )
        return points[-80:]
    except Exception:
        return []


def _quote_bundle(symbol: str, label: str) -> dict[str, Any]:
    ticker = yf.Ticker(symbol)
    last, prev = _safe_last(ticker)
    pct = _pct_change(last, prev)
    return {
        "symbol": symbol,
        "label": label,
        "last": last,
        "previous_close": prev,
        "change_pct": round(pct, 2) if pct is not None else None,
    }


def build_dashboard_payload() -> dict[str, Any]:
    nifty = yf.Ticker("^NSEI")
    nifty_last, nifty_prev = _safe_last(nifty)
    nifty_chart = _intraday_points(nifty)
    prev_high, prev_low, prev_close = _prev_day_range(nifty)

    bank = yf.Ticker("^NSEBANK")
    _, bank_prev = _safe_last(bank)
    bank_last, _ = _safe_last(bank)
    bank_pct = _pct_change(bank_last, bank_prev)

    vix_ticker = yf.Ticker("^INDIAVIX")
    vix_last, vix_prev = _safe_last(vix_ticker)
    vix_change = _pct_change(vix_last, vix_prev)

    global_markets = [
        _quote_bundle("^GSPC", "S&P 500"),
        _quote_bundle("^IXIC", "Nasdaq"),
        _quote_bundle("^DJI", "Dow Jones"),
        _quote_bundle("^N225", "Nikkei"),
        _quote_bundle("^HSI", "Hang Seng"),
        _quote_bundle("INR=X", "USD/INR"),
        _quote_bundle("CL=F", "Crude WTI"),
        _quote_bundle("GC=F", "Gold"),
        _quote_bundle("^TNX", "US 10Y Yield"),
    ]

    option_summary = fetch_option_chain_summary()
    market_breadth = fetch_market_breadth()

    gift_gap = option_summary.get("gift_gap_pts")
    if gift_gap is None and nifty_last and nifty_prev:
        gift_gap = round(nifty_last - nifty_prev, 1)

    nifty_change_pct = _pct_change(nifty_last, nifty_prev)

    prediction: PredictionResult = compute_prediction(
        gift_gap_pts=gift_gap,
        us_sp500_pct=global_markets[0]["change_pct"],
        us_nasdaq_pct=global_markets[1]["change_pct"],
        us_dow_pct=global_markets[2]["change_pct"],
        nikkei_pct=global_markets[3]["change_pct"],
        hang_seng_pct=global_markets[4]["change_pct"],
        usd_inr_pct=global_markets[5]["change_pct"],
        crude_pct=global_markets[6]["change_pct"],
        gold_pct=global_markets[7]["change_pct"],
        us_10y_pct=global_markets[8]["change_pct"],
        vix=vix_last,
        vix_change_pct=round(vix_change, 2) if vix_change is not None else None,
        pcr=option_summary.get("pcr"),
        fii_net_cr=option_summary.get("fii_net_cr"),
        dii_net_cr=option_summary.get("dii_net_cr"),
        max_call_strike=option_summary.get("max_call_strike"),
        max_put_strike=option_summary.get("max_put_strike"),
        max_pain=option_summary.get("max_pain"),
        nifty_close=nifty_prev or prev_close,
        nifty_last=nifty_last,
        nifty_change_pct=round(nifty_change_pct, 2) if nifty_change_pct is not None else None,
        bank_nifty_pct=round(bank_pct, 2) if bank_pct is not None else None,
        prev_day_high=prev_high,
        prev_day_low=prev_low,
    )

    return {
        "as_of": datetime.now(timezone.utc).isoformat(),
        "nifty": {
            "last": nifty_last,
            "previous_close": nifty_prev or prev_close,
            "prev_day_high": prev_high,
            "prev_day_low": prev_low,
            "change_pts": round(nifty_last - (nifty_prev or prev_close or nifty_last), 2)
            if nifty_last and (nifty_prev or prev_close)
            else None,
            "change_pct": round(nifty_change_pct, 2) if nifty_change_pct is not None else None,
            "chart": nifty_chart,
        },
        "bank_nifty": {
            "change_pct": round(bank_pct, 2) if bank_pct is not None else None,
        },
        "vix": {
            "last": vix_last,
            "previous_close": vix_prev,
            "change_pct": round(vix_change, 2) if vix_change is not None else None,
        },
        "global_markets": global_markets,
        "options": option_summary,
        "country_flows": build_country_flow_payload(),
        "market_breadth": market_breadth,
        "prediction": {
            "bias": prediction.bias,
            "confidence": prediction.confidence,
            "score": prediction.score,
            "summary": prediction.summary,
            "expected_gap_pts": prediction.expected_gap_pts,
            "today_move_label": prediction.today_move_label,
            "today_move_pct": prediction.today_move_pct,
            "expected_close": prediction.expected_close,
            "support": prediction.support,
            "resistance": prediction.resistance,
            "bullish_count": prediction.bullish_count,
            "bearish_count": prediction.bearish_count,
            "neutral_count": prediction.neutral_count,
            "action_plan": prediction.action_plan,
            "category_scores": [
                {
                    "category": c.category,
                    "score": c.score,
                    "signal_count": c.signal_count,
                }
                for c in prediction.category_scores
            ],
            "signals": [
                {
                    "name": s.name,
                    "category": s.category,
                    "value": s.value,
                    "score": s.score,
                    "weight": s.weight,
                    "detail": s.detail,
                }
                for s in prediction.signals
            ],
        },
        "disclaimer": (
            "Educational bias only — not investment advice. Signals use delayed/public "
            "data and may differ from live NSE feeds."
        ),
    }
