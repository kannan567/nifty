"""Aggregate market signals into a directional bias and today's move estimate."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Bias = Literal["BULLISH", "BEARISH", "NEUTRAL"]
MoveLabel = Literal["STRONG_UP", "MILD_UP", "FLAT", "MILD_DOWN", "STRONG_DOWN"]


@dataclass
class Signal:
    name: str
    category: str
    value: str
    score: float
    weight: float
    detail: str


@dataclass
class CategoryScore:
    category: str
    score: float
    signal_count: int


@dataclass
class PredictionResult:
    bias: Bias
    confidence: float
    score: float
    signals: list[Signal]
    summary: str
    expected_gap_pts: float | None
    today_move_label: MoveLabel
    today_move_pct: float
    expected_close: float | None
    support: float | None
    resistance: float | None
    category_scores: list[CategoryScore]
    bullish_count: int
    bearish_count: int
    neutral_count: int
    action_plan: str


def _clamp(value: float, low: float = -1.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _gift_nifty_score(gap_pts: float | None) -> tuple[float, str]:
    if gap_pts is None:
        return 0.0, "GIFT Nifty data unavailable"
    if gap_pts >= 150:
        return 1.0, f"Strong premium +{gap_pts:.0f} pts — gap-up likely"
    if gap_pts >= 50:
        return 0.6, f"Moderate premium +{gap_pts:.0f} pts — positive open bias"
    if gap_pts <= -150:
        return -1.0, f"Strong discount {gap_pts:.0f} pts — gap-down likely"
    if gap_pts <= -50:
        return -0.6, f"Moderate discount {gap_pts:.0f} pts — negative open bias"
    return 0.0, f"Flat implied gap ({gap_pts:+.0f} pts)"


def _pct_change_score(pct: float | None, label: str) -> tuple[float, str]:
    if pct is None:
        return 0.0, f"{label} data unavailable"
    if pct >= 0.8:
        return 0.8, f"{label} up {pct:+.2f}% — risk-on"
    if pct >= 0.2:
        return 0.4, f"{label} up {pct:+.2f}% — mildly positive"
    if pct <= -0.8:
        return -0.8, f"{label} down {pct:+.2f}% — risk-off"
    if pct <= -0.2:
        return -0.4, f"{label} down {pct:+.2f}% — mildly negative"
    return 0.0, f"{label} flat ({pct:+.2f}%)"


def _vix_score(vix: float | None, vix_change_pct: float | None) -> tuple[float, str]:
    if vix is None:
        return 0.0, "India VIX unavailable"
    detail = f"VIX at {vix:.2f}"
    score = 0.0
    if vix > 20:
        score -= 0.3
        detail += " — elevated fear"
    elif vix < 13:
        score += 0.2
        detail += " — low fear / complacency"
    if vix_change_pct is not None:
        if vix_change_pct > 5:
            score -= 0.4
            detail += f", rising {vix_change_pct:+.1f}%"
        elif vix_change_pct < -5:
            score += 0.3
            detail += f", falling {vix_change_pct:+.1f}%"
    return _clamp(score), detail


def _pcr_score(pcr: float | None) -> tuple[float, str]:
    if pcr is None:
        return 0.0, "PCR unavailable"
    if pcr >= 1.4:
        return 0.7, f"PCR {pcr:.2f} — oversold, bounce possible"
    if pcr >= 1.15:
        return 0.35, f"PCR {pcr:.2f} — mildly bullish positioning"
    if pcr <= 0.7:
        return -0.7, f"PCR {pcr:.2f} — overbought, pullback possible"
    if pcr <= 0.85:
        return -0.35, f"PCR {pcr:.2f} — mildly bearish positioning"
    return 0.0, f"PCR {pcr:.2f} — neutral"


def _flow_score(net_cr: float | None, label: str) -> tuple[float, str]:
    if net_cr is None:
        return 0.0, f"{label} data unavailable"
    if net_cr >= 1500:
        return 0.6, f"{label} net buy ₹{net_cr:.0f} Cr — supportive"
    if net_cr >= 300:
        return 0.3, f"{label} net buy ₹{net_cr:.0f} Cr"
    if net_cr <= -1500:
        return -0.6, f"{label} net sell ₹{abs(net_cr):.0f} Cr — pressure"
    if net_cr <= -300:
        return -0.3, f"{label} net sell ₹{abs(net_cr):.0f} Cr"
    return 0.0, f"{label} flows muted (₹{net_cr:.0f} Cr)"


def _session_score(change_pct: float | None) -> tuple[float, str]:
    if change_pct is None:
        return 0.0, "Intraday session data unavailable"
    if change_pct >= 0.6:
        return 0.75, f"Nifty already up {change_pct:+.2f}% — momentum long"
    if change_pct >= 0.2:
        return 0.4, f"Nifty up {change_pct:+.2f}% intraday — buyers active"
    if change_pct <= -0.6:
        return -0.75, f"Nifty already down {change_pct:+.2f}% — momentum short"
    if change_pct <= -0.2:
        return -0.4, f"Nifty down {change_pct:+.2f}% intraday — sellers active"
    return 0.0, f"Nifty flat intraday ({change_pct:+.2f}%)"


def _max_pain_score(spot: float | None, max_pain: float | None) -> tuple[float, str]:
    if spot is None or max_pain is None:
        return 0.0, "Max pain unavailable"
    diff = max_pain - spot
    if diff > 80:
        return 0.35, f"Spot below max pain {max_pain:.0f} — upward pull into expiry"
    if diff < -80:
        return -0.35, f"Spot above max pain {max_pain:.0f} — downward pull into expiry"
    return 0.0, f"Spot near max pain {max_pain:.0f} — pinning likely"


def _technical_score(
    spot: float | None,
    prev_high: float | None,
    prev_low: float | None,
    prev_close: float | None,
) -> tuple[float, str]:
    if spot is None or prev_high is None or prev_low is None or prev_close is None:
        return 0.0, "Technical levels unavailable"
    if spot > prev_high:
        return 0.6, f"Trading above prev day high {prev_high:.0f} — bullish breakout"
    if spot < prev_low:
        return -0.6, f"Trading below prev day low {prev_low:.0f} — bearish breakdown"
    mid = (prev_high + prev_low) / 2
    if spot > prev_close and spot > mid:
        return 0.3, f"Above prev close & mid-range — mild bullish structure"
    if spot < prev_close and spot < mid:
        return -0.3, f"Below prev close & mid-range — mild bearish structure"
    return 0.0, f"Inside prev range {prev_low:.0f}–{prev_high:.0f}"


def _global_composite_score(pcts: list[float | None]) -> tuple[float, str]:
    valid = [p for p in pcts if p is not None]
    if not valid:
        return 0.0, "Global composite unavailable"
    avg = sum(valid) / len(valid)
    if avg >= 0.5:
        return 0.7, f"Global risk-on composite {avg:+.2f}% avg"
    if avg >= 0.15:
        return 0.35, f"Global mildly positive {avg:+.2f}% avg"
    if avg <= -0.5:
        return -0.7, f"Global risk-off composite {avg:+.2f}% avg"
    if avg <= -0.15:
        return -0.35, f"Global mildly negative {avg:+.2f}% avg"
    return 0.0, f"Global mixed {avg:+.2f}% avg"


def _move_label(score: float) -> MoveLabel:
    if score >= 0.45:
        return "STRONG_UP"
    if score >= 0.15:
        return "MILD_UP"
    if score <= -0.45:
        return "STRONG_DOWN"
    if score <= -0.15:
        return "MILD_DOWN"
    return "FLAT"


def _action_plan(bias: Bias, move: MoveLabel, vix: float | None) -> str:
    high_vol = vix is not None and vix > 18
    if bias == "BULLISH":
        base = "Bias favours longs on dips toward support; avoid chasing large gap-ups."
        if move == "STRONG_UP":
            base = "Strong up day expected — buy pullbacks to VWAP/support; trail stops on extensions."
        return base + (" Reduce size — elevated VIX." if high_vol else "")
    if bias == "BEARISH":
        base = "Bias favours shorts on rallies into resistance; avoid catching falling knives."
        if move == "STRONG_DOWN":
            base = "Strong down day expected — sell rallies to resistance; respect put OI support."
        return base + (" Reduce size — elevated VIX." if high_vol else "")
    return (
        "Range day likely — trade opening range breakouts with tight stops; "
        "fade extremes at max OI strikes."
    )


def compute_prediction(
    *,
    gift_gap_pts: float | None,
    us_sp500_pct: float | None,
    us_nasdaq_pct: float | None,
    us_dow_pct: float | None,
    nikkei_pct: float | None,
    hang_seng_pct: float | None,
    usd_inr_pct: float | None,
    crude_pct: float | None,
    gold_pct: float | None,
    us_10y_pct: float | None,
    vix: float | None,
    vix_change_pct: float | None,
    pcr: float | None,
    fii_net_cr: float | None,
    dii_net_cr: float | None,
    max_call_strike: float | None,
    max_put_strike: float | None,
    max_pain: float | None,
    nifty_close: float | None,
    nifty_last: float | None,
    nifty_change_pct: float | None,
    bank_nifty_pct: float | None,
    prev_day_high: float | None,
    prev_day_low: float | None,
) -> PredictionResult:
    """Weighted signal aggregation for today's Nifty move."""
    signals: list[Signal] = []

    def add(
        name: str,
        category: str,
        raw_score: float,
        weight: float,
        value: str,
        detail: str,
    ) -> None:
        signals.append(
            Signal(
                name=name,
                category=category,
                value=value,
                score=_clamp(raw_score),
                weight=weight,
                detail=detail,
            )
        )

    g_score, g_detail = _gift_nifty_score(gift_gap_pts)
    add(
        "GIFT Nifty Gap",
        "Pre-Market",
        g_score,
        2.5,
        f"{gift_gap_pts:+.0f} pts" if gift_gap_pts is not None else "N/A",
        g_detail,
    )

    gc, gd = _global_composite_score(
        [us_sp500_pct, us_nasdaq_pct, us_dow_pct, nikkei_pct, hang_seng_pct]
    )
    add("Global Composite", "Global", gc, 2.0, gd.split(" ")[-2] if "avg" in gd else "N/A", gd)

    for label, pct, weight in [
        ("S&P 500", us_sp500_pct, 1.2),
        ("Nasdaq", us_nasdaq_pct, 1.0),
        ("Dow Jones", us_dow_pct, 0.9),
        ("Nikkei", nikkei_pct, 0.9),
        ("Hang Seng", hang_seng_pct, 0.9),
    ]:
        s, d = _pct_change_score(pct, label)
        add(label, "Global", s, weight, f"{pct:+.2f}%" if pct is not None else "N/A", d)

    if usd_inr_pct is not None:
        fx_score = _clamp(-usd_inr_pct * 0.15)
        fx_detail = (
            f"USD/INR {usd_inr_pct:+.2f}% — "
            + ("rupee weakness (caution)" if usd_inr_pct > 0.1 else "rupee stable/strong")
        )
        add("USD/INR", "Macro", fx_score, 0.9, f"{usd_inr_pct:+.2f}%", fx_detail)

    if crude_pct is not None:
        oil_score = _clamp(-crude_pct * 0.12)
        oil_detail = f"Crude {crude_pct:+.2f}% — " + (
            "headwind for India" if crude_pct > 0.5 else "neutral/supportive"
        )
        add("Crude Oil", "Macro", oil_score, 0.8, f"{crude_pct:+.2f}%", oil_detail)

    if gold_pct is not None:
        gold_score = _clamp(-gold_pct * 0.08)
        gold_detail = f"Gold {gold_pct:+.2f}% — " + (
            "safe-haven bid (risk-off)" if gold_pct > 0.4 else "neutral"
        )
        add("Gold", "Macro", gold_score, 0.5, f"{gold_pct:+.2f}%", gold_detail)

    if us_10y_pct is not None:
        yield_score = _clamp(-us_10y_pct * 0.2)
        yield_detail = f"US 10Y yield chg {us_10y_pct:+.2f}% — " + (
            "tighter financial conditions" if us_10y_pct > 0.5 else "stable yields"
        )
        add("US 10Y Yield", "Macro", yield_score, 0.6, f"{us_10y_pct:+.2f}%", yield_detail)

    vx, vd = _vix_score(vix, vix_change_pct)
    add("India VIX", "Volatility", vx, 1.4, f"{vix:.2f}" if vix is not None else "N/A", vd)

    px, pd = _pcr_score(pcr)
    add("Put-Call Ratio", "Options", px, 1.8, f"{pcr:.2f}" if pcr is not None else "N/A", pd)

    mp, md = _max_pain_score(nifty_last or nifty_close, max_pain)
    add(
        "Max Pain",
        "Options",
        mp,
        1.0,
        f"{max_pain:.0f}" if max_pain is not None else "N/A",
        md,
    )

    spot = nifty_last or nifty_close
    if spot and max_call_strike and max_put_strike:
        dist_call = max_call_strike - spot
        dist_put = spot - max_put_strike
        if dist_call < 100:
            oi_score = -0.35
            oi_detail = f"Call OI wall at {max_call_strike:.0f} (+{dist_call:.0f} pts) — resistance"
        elif dist_put < 100:
            oi_score = 0.35
            oi_detail = f"Put OI support at {max_put_strike:.0f} (-{dist_put:.0f} pts)"
        else:
            oi_score = 0.0
            oi_detail = f"OI range {max_put_strike:.0f} – {max_call_strike:.0f}"
        add(
            "Max OI Strikes",
            "Options",
            oi_score,
            1.1,
            f"{max_put_strike:.0f} / {max_call_strike:.0f}",
            oi_detail,
        )

    fx, fd = _flow_score(fii_net_cr, "FII")
    add(
        "FII Flow (prev)",
        "Flows",
        fx,
        1.2,
        f"₹{fii_net_cr:.0f} Cr" if fii_net_cr is not None else "N/A",
        fd,
    )

    dx, dd = _flow_score(dii_net_cr, "DII")
    add(
        "DII Flow (prev)",
        "Flows",
        dx,
        0.8,
        f"₹{dii_net_cr:.0f} Cr" if dii_net_cr is not None else "N/A",
        dd,
    )

    ss, sd = _session_score(nifty_change_pct)
    add(
        "Intraday Momentum",
        "Technical",
        ss,
        1.6,
        f"{nifty_change_pct:+.2f}%" if nifty_change_pct is not None else "N/A",
        sd,
    )

    ts, td = _technical_score(nifty_last, prev_day_high, prev_day_low, nifty_close)
    add("Price vs Prev Range", "Technical", ts, 1.3, f"{spot:.0f}" if spot else "N/A", td)

    if bank_nifty_pct is not None:
        bn_score = _clamp(bank_nifty_pct * 0.25)
        bn_detail = f"Bank Nifty {bank_nifty_pct:+.2f}% — " + (
            "banking leadership supports Nifty"
            if bank_nifty_pct > 0.2
            else "banking drag on Nifty"
            if bank_nifty_pct < -0.2
            else "banks in line with index"
        )
        add("Bank Nifty", "Sector", bn_score, 1.1, f"{bank_nifty_pct:+.2f}%", bn_detail)

    weighted_sum = sum(s.score * s.weight for s in signals)
    total_weight = sum(s.weight for s in signals) or 1.0
    normalized = weighted_sum / total_weight

    if normalized >= 0.22:
        bias: Bias = "BULLISH"
    elif normalized <= -0.22:
        bias = "BEARISH"
    else:
        bias = "NEUTRAL"

    bullish_count = sum(1 for s in signals if s.score > 0.15)
    bearish_count = sum(1 for s in signals if s.score < -0.15)
    neutral_count = len(signals) - bullish_count - bearish_count

    agreement = max(bullish_count, bearish_count) / max(len(signals), 1)
    confidence = min(92.0, abs(normalized) * 90 + agreement * 25 + 20)

    today_move_pct = round(normalized * 0.9, 2)
    move_label = _move_label(normalized)

    base_price = nifty_last or nifty_close
    expected_close = round(base_price * (1 + today_move_pct / 100), 2) if base_price else None

    support = max_put_strike or prev_day_low
    resistance = max_call_strike or prev_day_high

    categories: dict[str, list[float]] = {}
    for s in signals:
        categories.setdefault(s.category, []).append(s.score)
    category_scores = [
        CategoryScore(
            category=cat,
            score=round(sum(scores) / len(scores), 3),
            signal_count=len(scores),
        )
        for cat, scores in sorted(categories.items())
    ]

    move_text = {
        "STRONG_UP": "strong upward",
        "MILD_UP": "mild upward",
        "FLAT": "sideways / range-bound",
        "MILD_DOWN": "mild downward",
        "STRONG_DOWN": "strong downward",
    }[move_label]

    summary = (
        f"Today's Nifty move: **{move_text}** ({today_move_pct:+.2f}% expected from current levels). "
        f"{bullish_count} bullish vs {bearish_count} bearish signals out of {len(signals)}. "
    )
    if bias == "BULLISH":
        summary += "Overall bias is bullish — confirm with opening range before entry."
    elif bias == "BEARISH":
        summary += "Overall bias is bearish — watch support at max put OI / prev day low."
    else:
        summary += "Signals are mixed — prefer range strategies until direction clears."

    return PredictionResult(
        bias=bias,
        confidence=round(confidence, 1),
        score=round(normalized, 3),
        signals=signals,
        summary=summary.replace("**", ""),
        expected_gap_pts=gift_gap_pts,
        today_move_label=move_label,
        today_move_pct=today_move_pct,
        expected_close=expected_close,
        support=support,
        resistance=resistance,
        category_scores=category_scores,
        bullish_count=bullish_count,
        bearish_count=bearish_count,
        neutral_count=neutral_count,
        action_plan=_action_plan(bias, move_label, vix),
    )
