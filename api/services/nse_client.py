"""NSE public API client for option chain and flow summaries."""

from __future__ import annotations

from typing import Any

import requests

NSE_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/option-chain",
}


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update(NSE_HEADERS)
    s.get("https://www.nseindia.com", timeout=10)
    return s


def _compute_max_pain(
    call_oi_by_strike: dict[float, float],
    put_oi_by_strike: dict[float, float],
    spot: float,
) -> float | None:
    strikes = sorted(set(call_oi_by_strike) | set(put_oi_by_strike))
    nearby = [s for s in strikes if abs(s - spot) <= 800]
    if not nearby:
        return None

    min_pain = None
    best_strike = None
    for candidate in nearby:
        pain = 0.0
        for strike, oi in call_oi_by_strike.items():
            if strike < candidate:
                pain += (candidate - strike) * oi
        for strike, oi in put_oi_by_strike.items():
            if strike > candidate:
                pain += (strike - candidate) * oi
        if min_pain is None or pain < min_pain:
            min_pain = pain
            best_strike = candidate
    return best_strike


def _to_int(value: Any) -> int | None:
    if value is None or value == "" or value == "-":
        return None
    try:
        return int(str(value).replace(",", "").strip())
    except (ValueError, TypeError):
        return None


def _pick_capital_market_row(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    for row in rows:
        market_type = str(row.get("marketType") or row.get("market") or "").lower()
        if "capital" in market_type or market_type in ("cm", "equity"):
            return row
    return rows[0] if rows else None


def _breadth_from_row(row: dict[str, Any]) -> dict[str, int | None]:
    advances = _to_int(
        row.get("advances")
        or row.get("advance")
        or row.get("advancesCount")
        or row.get("noOfAdvances")
    )
    declines = _to_int(
        row.get("declines")
        or row.get("decline")
        or row.get("declinesCount")
        or row.get("noOfDeclines")
    )
    unchanged = _to_int(
        row.get("unchanged")
        or row.get("unchangedCount")
        or row.get("noOfUnchanged")
    )
    traded = _to_int(
        row.get("stocksTraded")
        or row.get("traded")
        or row.get("stockTraded")
        or row.get("noOfStocksTraded")
        or row.get("tradedStocks")
    )
    if traded is None and advances is not None:
        traded = advances + (declines or 0) + (unchanged or 0)
    return {
        "stocks_traded": traded,
        "advances": advances,
        "declines": declines,
        "unchanged": unchanged,
    }


def _parse_market_breadth_response(data: Any) -> dict[str, int | None]:
    empty: dict[str, int | None] = {
        "stocks_traded": None,
        "advances": None,
        "declines": None,
        "unchanged": None,
    }
    if not data:
        return empty

    if isinstance(data, dict):
        if any(k in data for k in ("advances", "declines", "unchanged", "stocksTraded")):
            return _breadth_from_row(data)

        for key in ("marketTurnoverDetailedList", "data", "marketState"):
            nested = data.get(key)
            if isinstance(nested, list) and nested:
                row = _pick_capital_market_row(nested)
                if row:
                    parsed = _breadth_from_row(row)
                    if parsed["advances"] is not None:
                        return parsed

        capital = data.get("capitalMarket") or data.get("cm")
        if isinstance(capital, dict):
            return _breadth_from_row(capital)

    if isinstance(data, list) and data:
        row = _pick_capital_market_row(data)
        if row:
            return _breadth_from_row(row)

    return empty


def fetch_market_breadth() -> dict[str, Any]:
    """Fetch NSE cash-market breadth: traded, advances, declines, unchanged."""
    fallback: dict[str, Any] = {
        "stocks_traded": None,
        "advances": None,
        "declines": None,
        "unchanged": None,
        "advance_decline_ratio": None,
        "source": "unavailable",
    }
    try:
        session = _session()
        session.headers["Referer"] = "https://www.nseindia.com/"
        for url in (
            "https://www.nseindia.com/api/market-turnover",
            "https://www.nseindia.com/api/marketStatus",
        ):
            resp = session.get(url, timeout=15)
            if resp.status_code != 200:
                continue
            parsed = _parse_market_breadth_response(resp.json())
            if parsed.get("advances") is None:
                continue
            advances = parsed["advances"]
            declines = parsed["declines"]
            ratio = round(advances / declines, 2) if advances and declines else None
            return {
                **parsed,
                "advance_decline_ratio": ratio,
                "source": "nse",
            }
        return {**fallback, "source": "nse_empty"}
    except Exception:
        return fallback


def fetch_fii_dii_flows() -> dict[str, float | None]:
    """Fetch latest FII/DII cash market flows from NSE."""
    result: dict[str, float | None] = {"fii_net_cr": None, "dii_net_cr": None}
    try:
        session = _session()
        resp = session.get(
            "https://www.nseindia.com/api/fiidiiTradeReact",
            timeout=15,
        )
        if resp.status_code != 200:
            return result
        rows = resp.json()
        if not rows:
            return result
        latest = rows[0]
        result["fii_net_cr"] = float(latest.get("fiiNetValue") or 0)
        result["dii_net_cr"] = float(latest.get("diiNetValue") or 0)
    except Exception:
        pass
    return result


def fetch_option_chain_summary() -> dict[str, Any]:
    """Return PCR, max OI strikes, max pain, and flows from NSE."""
    fallback: dict[str, Any] = {
        "pcr": None,
        "max_call_strike": None,
        "max_put_strike": None,
        "max_pain": None,
        "gift_gap_pts": None,
        "fii_net_cr": None,
        "dii_net_cr": None,
        "source": "unavailable",
        "strikes": [],
    }
    flows = fetch_fii_dii_flows()
    try:
        session = _session()
        resp = session.get(
            "https://www.nseindia.com/api/option-chain-indices?symbol=NIFTY",
            timeout=15,
        )
        if resp.status_code != 200:
            return {**fallback, **flows, "source": f"nse_http_{resp.status_code}"}

        payload = resp.json()
        records = payload.get("records", {})
        data = records.get("data", [])
        if not data:
            return {**fallback, **flows, "source": "nse_empty"}

        total_call_oi = 0.0
        total_put_oi = 0.0
        call_oi_by_strike: dict[float, float] = {}
        put_oi_by_strike: dict[float, float] = {}

        for row in data:
            strike = row.get("strikePrice")
            if strike is None:
                continue
            strike_f = float(strike)
            ce = row.get("CE") or {}
            pe = row.get("PE") or {}
            ce_oi = float(ce.get("openInterest") or 0)
            pe_oi = float(pe.get("openInterest") or 0)
            total_call_oi += ce_oi
            total_put_oi += pe_oi
            call_oi_by_strike[strike_f] = call_oi_by_strike.get(strike_f, 0) + ce_oi
            put_oi_by_strike[strike_f] = put_oi_by_strike.get(strike_f, 0) + pe_oi

        pcr = round(total_put_oi / total_call_oi, 2) if total_call_oi else None
        max_call = (
            max(call_oi_by_strike, key=call_oi_by_strike.get) if call_oi_by_strike else None
        )
        max_put = max(put_oi_by_strike, key=put_oi_by_strike.get) if put_oi_by_strike else None

        underlying = records.get("underlyingValue")
        gift_gap = None
        if underlying and records.get("previousClose"):
            gift_gap = round(float(underlying) - float(records["previousClose"]), 1)

        spot = float(underlying) if underlying else 0
        max_pain = _compute_max_pain(call_oi_by_strike, put_oi_by_strike, spot)

        strikes_preview = []
        sorted_strikes = sorted(set(call_oi_by_strike) | set(put_oi_by_strike))
        for strike in sorted_strikes:
            if abs(strike - spot) > 500:
                continue
            strikes_preview.append(
                {
                    "strike": strike,
                    "call_oi": int(call_oi_by_strike.get(strike, 0)),
                    "put_oi": int(put_oi_by_strike.get(strike, 0)),
                }
            )

        return {
            "pcr": pcr,
            "max_call_strike": max_call,
            "max_put_strike": max_put,
            "max_pain": max_pain,
            "gift_gap_pts": gift_gap,
            "fii_net_cr": flows.get("fii_net_cr"),
            "dii_net_cr": flows.get("dii_net_cr"),
            "underlying": underlying,
            "source": "nse",
            "strikes": strikes_preview[:25],
        }
    except Exception:
        return {**fallback, **flows}
